#!/usr/bin/env python3
"""compiler82 系統A: 残FAIL縮小。

loca 区間の中間ずれ。compiler81 は loca 値の形・単調性・
両端整合を閉じたが、区間の中間ずれ (単調性・両端は正しい
がグリフ境界がデータ内部と食い違う形) は残FAILだった。
実測 (是正前): 実態3グリフ (loca=[0,40,66,92]・glyf長
92B) の合成フォントで中間値を隣接値へ寄せた
[0,66,66,92]・[0,40,40,92] は modify_file を素通りし
中間グリフ H が空化して黙って出力され (cmap は空グリフ
を指したまま)、中間値-4 ([0,36,66,92]・[0,40,62,92])
は未捕捉 struct.error、+4 は輪郭数0走査の TH070 だけが
止めていた。直接 TTFont の loca.locations 中間ずれも
glyf 未実体化ではグリフ空化のまま出力され、glyf
実体化済みでは保存時に黙って正規化されていた
(実体化状態で結果が変わる)。候補のうち実体化済み post
の numGlyphs 欄不整合は大きい側 (4・99) が名前・輪郭を
保ったまま正規化され小さい側は既存 TH070 (0 は実体化
自体が未捕捉 ValueError)、Unicode cmap を持たない形
(空 cmap・Mac 形式のみ) は modify_file では正しく保持
され modify_source の未捕捉 TypeError のみであったため、
グリフ自体が黙って消える本クラスを最も安全側でないと
判断した。

是正は、各 loca 区間が空・全ゼロパディングであるか、
区間先頭からグリフデータ (単純・輪郭数0・複合) が
厳密に読めて消費長が区間内に収まり、残りがゼロ
パディングのみであることを TH070 で止めることである
(instructionLength は uint16 として数える)。判定は
_check_num_glyphs 内で全入口 (open_input・make_plan・
apply_modify・plan_bases・generate_payload・
program_from_source) 共通に行い、make_plan 後破壊・
make_plan 迂回でも部分変更前に止める。lazy 入力は
loca・glyf を実体化しない。空グリフ・グリフ間ゼロ
パディング・長形式の奇数オフセット・glyf 両端のゼロ
パディングは既存受理として維持する。
正常入力の生成バイトは不変である。

残FAIL: 生 glyf が読めない構築形での中間ずれ・末尾
整合、輪郭数-2以下 (var複合等) の消費長、区間が偶然
有効な別グリフとして読める形、実体化済み post での
numGlyphs 欄不整合、Unicode cmap を持たない形、必須
テーブル内容の構造不正全般の残り、後方ジャンプ越し
保持状態、上界証明不能な動的添字/点番号、非単点
FDEF ID、CVT 規範の本文明記、注釈なし素通り
(意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・
非0終了。
"""
from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from array import array
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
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


def patch_loca(data: bytes, values) -> bytes:
    """短形式 loca の値を書き換えチェックサムを合わせる。"""
    data = bytearray(data)
    num_tables = struct.unpack('>H', data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4] != b'loca':
            continue
        offset, length = struct.unpack(
            '>II', data[entry + 8:entry + 16])
        for j, value in enumerate(values):
            struct.pack_into('>H', data, offset + 2 * j,
                             value // 2)
        checksum = mp._table_checksum(bytes(data), 'loca',
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError('loca テーブルがない')


def rebuild_sfnt(data: bytes, replace) -> bytes:
    """テーブル差し替えで sfnt を組み直す (長形式 loca 用)。"""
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


def long_loca_font(td, values, glyf_insert=None):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    data = Path(base).read_bytes()

    def head(raw):
        raw = bytearray(raw)
        struct.pack_into('>h', raw, 50, 1)
        return bytes(raw)

    replace = {'head': head,
               'loca': lambda _raw: struct.pack('>4I', *values)}
    if glyf_insert is not None:
        pos, pad = glyf_insert
        replace['glyf'] = lambda raw: raw[:pos] + pad + raw[pos:]
    path = str(Path(td) / 'long.ttf')
    Path(path).write_bytes(rebuild_sfnt(data, replace))
    return path


def write_bad_loca(td, values):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    bad = str(Path(td) / 'bad.ttf')
    Path(bad).write_bytes(
        patch_loca(Path(base).read_bytes(), values))
    return bad


def direct_font(td, materialize_glyf=False):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    if materialize_glyf:
        _glyf = font['glyf']
    return font


def expect_direct_bad(label, values, *needles,
                      materialize_glyf=False):
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, materialize_glyf)
        font['loca'].locations = values
        before = set(font.keys())
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and all(n in e.message for n in needles)
                  and set(font.keys()) == before,
                  f"({e.code}: {e.message})")
        except Exception as e:
            check(label, False,
                  f'(未捕捉 {type(e).__name__}: {e})')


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
    # --- ファイル: 生 loca (短形式) の中間ずれ ---
    for label, values, needles in (
            ('隣接値へ寄せH空化', [0, 66, 66, 92],
             ('gid=0', '区間', '非ゼロ')),
            ('隣接値へ寄せA区間混入', [0, 40, 40, 92],
             ('gid=2', '区間', '非ゼロ')),
            ('中間値-4', [0, 36, 66, 92], ('gid=0', '切断')),
            ('中間値+4', [0, 44, 66, 92],
             ('gid=0', '区間', '非ゼロ')),
            ('中間値2-4', [0, 40, 62, 92], ('gid=1', '切断')),
            ('中間値2+4', [0, 40, 70, 92],
             ('gid=1', '区間', '非ゼロ'))):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad_loca(td, values)
            expect_th070(f'ファイル loca{label} '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         *needles)
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad_loca(td, [0, 66, 66, 92])
        expect_th070('ファイル loca中間ずれ '
                     '-> open_input TH070',
                     lambda: mp.open_input(bad), '区間')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad_loca(td, [0, 40, 40, 92])
        expect_th070('ファイル loca中間ずれ '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     '区間')

    # --- ファイル: 生 loca (長形式) ---
    with tempfile.TemporaryDirectory() as td:
        path = long_loca_font(td, [0, 66, 66, 92])
        expect_th070('長形式 loca中間ずれ -> TH070',
                     lambda: mp.modify_file(
                         path, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     '区間', '非ゼロ')
    with tempfile.TemporaryDirectory() as td:
        # グリフ間1Bパディングで奇数オフセット (実在形)。
        path = long_loca_font(td, [0, 41, 67, 93],
                              glyf_insert=(40, b'\0'))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('長形式 奇数オフセット -> 受理 (既存受理維持)',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])

    # --- 直接 TTFont: loca.locations の中間ずれ ---
    for label, values, needles in (
            ('隣接値へ寄せ', [0, 66, 66, 92], ('区間', '非ゼロ')),
            ('中間値-4', [0, 36, 66, 92], ('区間', '切断')),
            ('中間値+4', [0, 44, 66, 92], ('区間', '非ゼロ'))):
        expect_direct_bad(f'直接 loca.locations{label} '
                          '-> make_plan TH070',
                          values, *needles)
    # glyf 実体化済みでも黙って正規化しない。
    for label, values in (('隣接値へ寄せ', [0, 66, 66, 92]),
                          ('中間値-4', [0, 36, 66, 92])):
        expect_direct_bad(f'直接 glyf実体化済み loca{label} '
                          '-> TH070',
                          values, '区間',
                          materialize_glyf=True)

    # --- 他入口・make_plan後破壊・迂回 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['loca'].locations = [0, 66, 66, 92]
        expect_th070('loca中間ずれ -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     '区間')
        expect_th070('loca中間ずれ -> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     '区間')
        expect_th070('loca中間ずれ -> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     '区間')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['loca'].locations = [0, 66, 66, 92]
        before = set(font.keys())
        expect_th070('make_plan後 loca中間ずれ '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '区間')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font['loca'].locations = [0, 40, 40, 92]
        before = set(font.keys())
        expect_th070('make_plan迂回 loca中間ずれ '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '区間')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        got = full_roundtrip(td, font)
        check('正常 loca -> 受理・保持',
              contours(got)
              == [('.notdef', 2), ('H', 1), ('A', 1)]
              and list(got['loca'].locations) == LOCA)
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
              contours(got)
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        check('正常入力 modify_source -> 受理',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    # 空グリフ (隣接値が等しく末尾は glyf 長と一致)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, [('H', 0x48, RECT), ('A', 0x41, [])])
        mp.modify_file(base, out, mp.ModifyConfig(), mp.Payload())
        check('末尾空グリフ -> 受理',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 0)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base, [('H', 0x48, []), ('A', 0x41, [])])
        mp.modify_file(base, out, mp.ModifyConfig(), mp.Payload())
        check('空グリフ複数 -> 受理',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 0), ('A', 0)])
    # グリフ間ゼロパディング (区間がグリフデータより長い形)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        data = rebuild_sfnt(
            Path(base).read_bytes(),
            {'loca': lambda _raw: struct.pack('>4H', 0, 22, 35, 48),
             'glyf': lambda raw: raw[:40] + b'\0' * 4 + raw[40:]})
        path = str(Path(td) / 'gap.ttf')
        Path(path).write_bytes(data)
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('グリフ間ゼロパディング -> 受理 (既存受理維持)',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    # glyf 両端のゼロパディング (Sazanami 末尾ゼロ4Bの同形)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        data = rebuild_sfnt(
            Path(base).read_bytes(),
            {'glyf': lambda raw: raw + b'\0' * 4})
        path = str(Path(td) / 'tailpad.ttf')
        Path(path).write_bytes(data)
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('glyf末尾ゼロパディング -> 受理 (既存受理維持)',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        data = rebuild_sfnt(
            Path(base).read_bytes(),
            {'loca': lambda _raw: struct.pack(
                '>4H', 2, 22, 35, 48),
             'glyf': lambda raw: b'\0' * 4 + raw})
        path = str(Path(td) / 'headpad.ttf')
        Path(path).write_bytes(data)
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('glyf先頭ゼロパディング -> 受理 (既存受理維持)',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    for label, values in (('tuple', tuple(LOCA)),
                          ('array', array('I', LOCA))):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            font['loca'].locations = values
            got = full_roundtrip(td, font)
            check(f'loca.locations {label}形 -> 受理',
                  list(got['loca'].locations) == LOCA)

    # --- stub 単体 (生 glyf バイト列で区間消費長を判定) ---
    def header(n_contours):
        return struct.pack('>hhhhh', n_contours, 0, 0, 100, 100)

    # 単純1輪郭4点: endPts・命令長0・フラグ4・座標16B。
    simple = (header(1) + struct.pack('>HH', 3, 0)
              + b'\x01' * 4 + b'\0' * 16)
    # 複合: 部品2件 (2件目に命令あり) + 命令2B。
    composite = (header(-1)
                 + struct.pack('>HH', 0x0021, 1) + b'\0' * 4
                 + struct.pack('>HH', 0x0101, 1) + b'\0' * 4
                 + struct.pack('>H', 2) + b'\x00\x00')
    # 輪郭数0 + 埋め込み命令2B。
    zero = header(0) + struct.pack('>H', 2) + b'\x00\x00'

    def stub_font(glyf_data, locations, num_glyphs=None):
        if num_glyphs is None:
            num_glyphs = len(locations) - 1
        font = {
            'head': SimpleNamespace(indexToLocFormat=1),
            'maxp': SimpleNamespace(numGlyphs=num_glyphs),
            'loca': SimpleNamespace(locations=list(locations)),
        }
        if glyf_data is not None:
            font['glyf'] = SimpleNamespace(data=glyf_data)
        return font

    check('stub 単純・複合・輪郭数0 -> 受理',
          mp._check_num_glyphs(stub_font(
              simple + composite + zero,
              [0, len(simple), len(simple) + len(composite),
               len(simple) + len(composite) + len(zero)]))
          is None)
    check('stub 区間ゼロパディング・全ゼロ区間・空区間 -> 受理',
          mp._check_num_glyphs(stub_font(
              simple + b'\0' * 6,
              [0, len(simple) + 4, len(simple) + 6,
               len(simple) + 6]))
          is None)
    # instructionLength 32,768 は uint16 として数える。
    big_instr = (header(1) + struct.pack('>HH', 3, 32768)
                 + b'\0' * 32768 + b'\x01' * 4 + b'\0' * 16)
    check('stub instructionLength=32768 -> 受理 (uint16)',
          mp._check_num_glyphs(stub_font(
              big_instr, [0, len(big_instr)])) is None)
    # compiler84: 輪郭数-2以下は対象外として TH070
    # (本弾で閉じる対象の旧期待追随。期待緩和ではない)。
    expect_th070('stub var複合 (輪郭数-2) -> TH070 (compiler84)',
                 lambda: mp._check_num_glyphs(stub_font(
                     header(-2) + b'\x01' * 20,
                     [0, 30])),
                 '輪郭数 -2', '-2以下')
    check('stub glyf無し中間ずれ -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font(
              None, [0, 66, 66, 92])) is None)
    for label, font, needle in (
            ('stub 単純+非ゼロ余り',
             stub_font(simple + b'\x01\x01',
                       [0, len(simple) + 2]), '非ゼロ'),
            ('stub 複合+非ゼロ余り',
             stub_font(composite + b'\x01\x01',
                       [0, len(composite) + 2]), '非ゼロ'),
            ('stub 輪郭数0+非ゼロ余り',
             stub_font(zero + b'\x01\x01',
                       [0, len(zero) + 2]), '非ゼロ'),
            ('stub 座標切断',
             stub_font(simple[:-4], [0, len(simple) - 4]),
             '座標列が切断'),
            ('stub フラグ切断',
             stub_font(simple[:15], [0, 15]), 'フラグ列が切断'),
            ('stub フラグ過剰',
             stub_font(header(1) + struct.pack('>HH', 3, 0)
                       + bytes([0x09, 10]) + b'\0' * 40,
                       [0, 56]), '超過'),
            ('stub 命令列切断',
             stub_font(header(1) + struct.pack('>HH', 3, 100)
                       + b'\0' * 10, [0, 24]), '命令列が切断'),
            ('stub コンポーネント切断',
             stub_font(header(-1) + struct.pack('>HH', 0x0021, 1)
                       + b'\0' * 4, [0, 18]),
             'コンポーネント列が切断'),
            ('stub ヘッダ長未満非ゼロ',
             stub_font(b'\x00\x01\x00\x00', [0, 4]),
             'ヘッダ長未満')):
        expect_th070(f'{label} -> TH070',
                     lambda font=font: mp._check_num_glyphs(font),
                     '区間', needle)

    # --- 実フォント ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} loca区間検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        unmaterialized = all(
            font.tables.get(tag) is None
            for tag in ('head', 'maxp', 'loca', 'glyf', 'post',
                        'hmtx'))
        num = font['maxp'].numGlyphs
        check(f'{label} loca区間正常・実体化なし',
              unmaterialized and num >= 1
              and len(font.getGlyphOrder()) == num,
              f'(numGlyphs={num})')

    # --- 分類不変形のハッシュ一致 ---
    # Standalone Alignのみは compiler40/41 ピン。Modify は
    # 区間判定を無効化した出力とバイト一致することでも
    # 正常入力不変を固定する。
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got_hash.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got_hash[:12]}…)")
    hashes = []
    for disable in (False, True):
        orig = mp._check_loca_intervals
        if disable:
            mp._check_loca_intervals = lambda *a, **k: None
        try:
            with tempfile.TemporaryDirectory() as td:
                out = str(Path(td) / 'out.ttf')
                srcmod.modify_source(
                    DEJAVU, out, mp.ModifyConfig(),
                    f'glyph("H") {{ {MALIGN} }}')
                hashes.append(hashlib.sha256(
                    Path(out).read_bytes()).hexdigest())
        finally:
            mp._check_loca_intervals = orig
    check('Modify Align: 出力バイト不変 (区間判定有無で一致)',
          hashes[0] == hashes[1]
          and hashes[0].startswith('a44655de8212ebc8'),
          f"({hashes[0][:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
