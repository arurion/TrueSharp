#!/usr/bin/env python3
"""compiler81 系統A: 残FAIL縮小。

loca の値自体。compiler75 は loca の件数・長さを閉じたが、
値自体は残FAILだった。実測 (是正前): 実態3グリフ
(loca=[0,40,66,92]・glyf長92B) の合成フォントで生 loca
末尾切断 [0,40,66,66] は modify_file を素通りし末尾
グリフ A が空化して出力され、末尾78・88は未捕捉
struct.error、先頭40・全ゼロ・全末尾値はグリフが空化
して黙って出力され、逆転・末尾192は open_input の生
走査だけが TH070 としていた。直接 TTFont の
loca.locations 逆転・範囲外・負・文字列・None・bool・
短形式の奇数は glyf 未実体化で未捕捉例外、float・数値
文字列は黙って変換され、glyf 実体化済みでは逆転・
文字列・範囲外が保存時に黙って正規化されていた
(実体化状態で結果が変わる)。

是正は、loca の値が宣言形式で書ける整数であること
(短形式は偶数・131070以下、長形式は uint32。bool・
float・文字列は数えない)、単調非減少であること、生
glyf 長が読める場合は loca 区間列が glyf の非ゼロ
バイト全体を覆うこと (末尾が glyf 長を超えず、先頭
より前・末尾より後はゼロパディングのみ。Sazanami
Gothic は glyf 末尾にゼロ4Bを持つ実在形) を TH070 で
止めることである。
判定は _check_num_glyphs 内で全入口 (open_input・
make_plan・apply_modify・plan_bases・generate_payload・
program_from_source) 共通に行い、make_plan 後破壊・
make_plan 迂回でも部分変更前に止める。lazy 入力は
loca・glyf を実体化しない。空グリフ (隣接値が等しい
形)・グリフ間パディング・長形式の奇数オフセット
(システムフォントに実在)・glyf 両端のゼロパディング
は既存受理として維持する。
正常入力の生成バイトは不変である。

残FAIL: 区間の中間ずれ (単調性・両端は正しいがグリフ
境界がデータ内部と食い違う形。グリフデータ自体の構造
判定)、生 glyf 長が読めない構築形での末尾整合、実体化
済み post での numGlyphs 欄不整合 (欄を保持しないため
証明不能)、Unicode cmap を持たない形、必須テーブル
内容の構造不正全般の残り、後方ジャンプ越し保持状態、
上界証明不能な動的添字/点番号、非単点 FDEF ID、CVT
規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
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
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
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
    # --- ファイル: 生 loca (短形式) の値不正 ---
    for label, values, needles in (
            ('末尾切断=前値', [0, 40, 66, 66], ('末尾', 'glyf')),
            ('末尾glyf超過', [0, 40, 66, 192], ('末尾', '192')),
            ('先頭40', [40, 40, 66, 92], ('loca[0]=40',)),
            ('先頭2', [2, 40, 66, 92], ('loca[0]=2',)),
            ('逆転', [0, 66, 40, 92], ('逆転',)),
            ('全ゼロ', [0, 0, 0, 0], ('末尾',)),
            ('全末尾値', [92, 92, 92, 92], ('loca[0]=92',))):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad_loca(td, values)
            expect_th070(f'ファイル loca{label} '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         *needles)
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad_loca(td, [0, 40, 66, 78])
        expect_th070('ファイル loca末尾78 -> open_input TH070',
                     lambda: mp.open_input(bad), '末尾', '78')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad_loca(td, [0, 40, 66, 88])
        expect_th070('ファイル loca末尾88 '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     '末尾', '88')

    # --- ファイル: 生 loca (長形式) ---
    with tempfile.TemporaryDirectory() as td:
        path = long_loca_font(td, LOCA)
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('長形式 loca正常 -> 受理',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])
    with tempfile.TemporaryDirectory() as td:
        path = long_loca_font(td, [0, 40, 66, 66])
        expect_th070('長形式 loca末尾切断 -> TH070',
                     lambda: mp.modify_file(
                         path, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     '末尾')
    with tempfile.TemporaryDirectory() as td:
        path = long_loca_font(td, [0, 66, 40, 92])
        expect_th070('長形式 loca逆転 -> TH070',
                     lambda: mp.open_input(path), '逆転')
    with tempfile.TemporaryDirectory() as td:
        # グリフ間1Bパディングで奇数オフセット (実在形)。
        path = long_loca_font(td, [0, 41, 67, 93],
                              glyf_insert=(40, b'\0'))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('長形式 奇数オフセット -> 受理 (既存受理維持)',
              contours(TTFont(out))
              == [('.notdef', 2), ('H', 1), ('A', 1)])

    # --- 直接 TTFont: loca.locations の値不正 ---
    for label, values, needles in (
            ('逆転', [0, 66, 40, 92], ('逆転',)),
            ('範囲外末尾', [0, 40, 66, 10000], ('末尾',)),
            ('末尾切断', [0, 40, 66, 66], ('末尾',)),
            ('先頭40', [40, 40, 66, 92], ('loca.locations[0]',)),
            ('文字列', [0, 'x', 66, 92], ('整数でなく',)),
            ('数値文字列', [0, '40', 66, 92], ('整数でなく',)),
            ('float', [0, 40.5, 66, 92], ('整数でなく',)),
            ('float整数値', [0, 40.0, 66, 92], ('整数でなく',)),
            ('bool', [0, True, 66, 92], ('整数でなく',)),
            ('None', [0, None, 66, 92], ('整数でなく',)),
            ('負', [-4, 40, 66, 92], ('短形式',)),
            ('短形式奇数', [0, 41, 66, 92], ('短形式',)),
            ('短形式容量超過', [0, 40, 66, 131072], ('短形式',)),
            ('array浮動小数', array('d', LOCA), ('整数でなく',))):
        expect_direct_bad(f'直接 loca.locations{label} '
                          '-> make_plan TH070',
                          values, *needles)
    # glyf 実体化済みでも黙って正規化しない。
    for label, values, needles in (
            ('逆転', [0, 66, 40, 92], ('逆転',)),
            ('文字列', [0, 'x', 66, 92], ('整数でなく',)),
            ('末尾切断', [0, 40, 66, 66], ('末尾',))):
        expect_direct_bad(f'直接 glyf実体化済み loca{label} '
                          '-> TH070',
                          values, *needles,
                          materialize_glyf=True)

    # --- 他入口・make_plan後破壊・迂回 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['loca'].locations = [0, 40, 66, 66]
        expect_th070('loca末尾切断 -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     '末尾')
        expect_th070('loca末尾切断 -> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     '末尾')
        expect_th070('loca末尾切断 -> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     '末尾')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['loca'].locations = [0, 40, 66, 66]
        before = set(font.keys())
        expect_th070('make_plan後 loca末尾切断 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '末尾')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font['loca'].locations = [0, 66, 40, 92]
        before = set(font.keys())
        expect_th070('make_plan迂回 loca逆転 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '逆転')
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
    # グリフ間パディング (区間がグリフデータより長い形)。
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
        check('グリフ間パディング -> 受理 (既存受理維持)',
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

    # --- stub 単体 ---
    def stub_font(locations=LOCA, loc_format=0):
        return {
            'head': SimpleNamespace(indexToLocFormat=loc_format),
            'maxp': SimpleNamespace(numGlyphs=3),
            'loca': SimpleNamespace(locations=list(locations)),
        }

    check('stub 正常 (glyf無し) -> 受理',
          mp._check_num_glyphs(stub_font()) is None)
    check('stub 長形式奇数オフセット -> 受理',
          mp._check_num_glyphs(stub_font(
              [0, 41, 67, 93], loc_format=1)) is None)
    check('stub glyf長不明の末尾ずれ -> 受理 (残FAIL境界)',
          mp._check_num_glyphs(stub_font([0, 40, 66, 66]))
          is None)
    for label, font, needle in (
            ('stub 逆転', stub_font([0, 66, 40, 92]), '逆転'),
            ('stub 先頭非0', stub_font([40, 40, 66, 92]),
             'loca.locations[0]'),
            ('stub 文字列', stub_font([0, 'x', 66, 92]),
             '整数でなく'),
            ('stub 短形式奇数', stub_font([0, 41, 66, 92]),
             '短形式'),
            ('stub 長形式容量超過',
             stub_font([0, 40, 66, 2 ** 32], loc_format=1),
             '長形式')):
        expect_th070(f'{label} -> TH070',
                     lambda font=font: mp._check_num_glyphs(font),
                     needle)

    # --- 実フォント ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} loca検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        unmaterialized = all(
            font.tables.get(tag) is None
            for tag in ('head', 'maxp', 'loca', 'glyf', 'post',
                        'hmtx'))
        num = font['maxp'].numGlyphs
        check(f'{label} loca正常・実体化なし',
              unmaterialized and num >= 1
              and len(font.getGlyphOrder()) == num,
              f'(numGlyphs={num})')

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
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
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got_hash = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got_hash.startswith('53c105f0ba31503a'),
              f"({got_hash[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
