#!/usr/bin/env python3
"""compiler78 系統A: 残FAIL縮小。

glyphOrder 重複・空名・None と post.glyphOrder 一時属性の
形。compiler75 はキャッシュ済み glyphOrder の型と件数、
compiler76 は post 形式別内容を閉じたが、グリフ順そのもの
の空名・重複と一時属性の形は残FAILだった。実測 (是正前):
直接 TTFont で font.glyphOrder を重複名にすると全入口を
素通りし、glyf 辞書のキー衝突で一方の輪郭が消え、保存・
再読込で後方が 'H#1' へ黙って改名され cmap もその名を
指した (形式1.0・3.0・4.0 でも輪郭消失は同形)。空名は
'glyphNNNNN' へ黙って改名され、font.glyphOrder=None と
キャッシュ削除後の消費済み一時属性は未捕捉
TypeError/TTLibError となった。post 実体化済み・font
未キャッシュで post.glyphOrder を重複・空名・切断・
None (形式2.0)・削除にすると、壊れた出力・cmap 由来名
への黙った再導出・未捕捉 TTLibError となった。実体化済み
post 形式2.0 で mapping に無い256文字以上・latin-1 で
書けない名は保存時に未捕捉例外となった。

是正は、キャッシュ済み glyphOrder と (font 未キャッシュ
時の) post.glyphOrder 一時属性が None でなく空名・重複を
含まないグリフ名の列で件数が numGlyphs と一致し、実体化
済み post 形式2.0 で mapping に無い名が255文字以下の
latin-1 であることを TH070 で止めることである。生 post
の重複 PostScript 名 (LiberationSerif 系に実在し
'#連番' + mapping で一意化して導出される)、形式3.0 の
post.glyphOrder=None (正常な一時状態)、キャッシュ済み
での post.glyphOrder 残存、tuple、空白・記号・latin-1
非ASCII・255文字の名、mapping 付け替え済みの長い内部名は
既存受理として維持する (形式1.0・4.0 で宣言形式へ往復
できない名は compiler90 で、形式3.0 で cmap からの
再導出名と食い違う長い内部名は compiler94 で TH070 へ
追随した)。
判定は全入口で glyphOrder 導出より前に行い、make_plan 後
破壊・make_plan 迂回でも部分変更前に止める。lazy 入力は
post を実体化しない。正常入力の生成バイトは不変である
(システムの glyf フォント1,844件は導出後の glyphOrder
に重複・空名・256文字以上・latin-1 外の名なし)。

残FAIL: 逆引きキャッシュ (_reverseGlyphOrderDict) の
陳腐化、lazy 入力へ手で置いたキャッシュの長い名の
mapping 判定 (post 未実体化では生 post 保持で落ちない)、
loca の値自体、cmap の参照先欠落、必須テーブル内容の
構造不正全般の残り、後方ジャンプ越し保持状態、上界証明
不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の本文
明記、注釈なし素通り (意図的維持)、UNINTEGRATED 3件。
失敗は FAIL 明示・非0終了。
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
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.standardGlyphOrder import (  # noqa: E402
    standardGlyphOrder)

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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT), ('A', 0x41, RECT)],
                  [1000, 1000], lsbs=[100, 100])


def direct_font(td, cache=True):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    if cache:
        _order = font.getGlyphOrder()
    return font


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


def patch_table(data: bytes, tag: str, writes=()) -> bytes:
    """テーブルの欄値を差し替え、チェックサムを整合させる。"""
    data = bytearray(data)
    num_tables = struct.unpack('>H', data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4] != tag.encode():
            continue
        offset, length = struct.unpack(
            '>II', data[entry + 8:entry + 16])
        for off, fmt, value in writes:
            struct.pack_into(fmt, data, offset + off, value)
        checksum = mp._table_checksum(bytes(data), tag,
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError(f'{tag} テーブルがない')


def expect_bad_order(label, mutate, *needles):
    """直接 TTFont の glyphOrder 不正 -> make_plan TH070、
    テーブル集合は不変。"""
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        mutate(font)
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


def expect_bad_temp(label, value, *needles, fmt=None,
                    delete=False):
    """post 実体化済み・font 未キャッシュの一時属性不正
    -> make_plan TH070。"""
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        post = font['post']
        if fmt is not None:
            post.formatType = fmt
        if delete:
            delattr(post, 'glyphOrder')
        else:
            post.glyphOrder = value
        before = set(font.keys())
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and all(n in e.message for n in needles)
                  and set(font.keys()) == before
                  and not hasattr(font, 'glyphOrder'),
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


def main() -> int:
    # --- キャッシュ済み glyphOrder: 重複・空名・None ---
    # 是正前は輪郭消失・黙った改名・未捕捉例外だった。
    for label, order, needle in (
            ('重複 H,H', ['.notdef', 'H', 'H'], '重複'),
            ('重複 .notdef', ['.notdef', '.notdef', 'A'], '重複'),
            ('tuple重複', ('.notdef', 'H', 'H'), '重複'),
            ('空名 中間', ['.notdef', '', 'A'], '空'),
            ('空名 .notdef', ['', 'H', 'A'], '空'),
            ('全て空名', ['', '', ''], '空')):
        expect_bad_order(
            f'glyphOrder {label} -> make_plan TH070',
            lambda f, o=order: setattr(f, 'glyphOrder', o),
            'glyphOrder', needle)
    expect_bad_order(
        'setGlyphOrder重複 -> make_plan TH070',
        lambda f: f.setGlyphOrder(['.notdef', 'H', 'H']),
        'glyphOrder', '重複')
    expect_bad_order(
        'glyphOrder=None -> make_plan TH070',
        lambda f: setattr(f, 'glyphOrder', None),
        'glyphOrder=None')
    expect_bad_order(
        'glyphOrder削除 (一時属性消費済み) -> make_plan TH070',
        lambda f: delattr(f, 'glyphOrder'),
        'post.glyphOrder')
    for fmt in (1.0, 3.0, 4.0):
        expect_bad_order(
            f'post形式{fmt} glyphOrder重複 -> make_plan TH070',
            lambda f, v=fmt: (setattr(f['post'], 'formatType', v),
                              setattr(f, 'glyphOrder',
                                      ['.notdef', 'H', 'H'])),
            'glyphOrder', '重複')
    expect_bad_order(
        'post形式3.0 glyphOrder空名 -> make_plan TH070',
        lambda f: (setattr(f['post'], 'formatType', 3.0),
                   setattr(f, 'glyphOrder', ['.notdef', '', 'A'])),
        'glyphOrder', '空')
    # compiler90 追随: 形式1.0 で標準名列と一致しない順
    # (256文字内部名を含む) は保存時に名が化けるため TH070。
    expect_bad_order(
        'post形式1.0 256文字内部名 -> make_plan TH070 '
        '(compiler90追随)',
        lambda f: (setattr(f['post'], 'formatType', 1.0),
                   setattr(f, 'glyphOrder',
                           ['.notdef', 'H', 'x' * 256])),
        'post 形式1.0', '標準名')
    # 実体化済み post 形式2.0 で書けない名 (是正前は保存時
    # 未捕捉 ValueError/UnicodeEncodeError)。
    expect_bad_order(
        'glyphOrder 256文字 -> make_plan TH070',
        lambda f: setattr(f, 'glyphOrder',
                          ['.notdef', 'H', 'x' * 256]),
        'glyphOrder', '255')
    expect_bad_order(
        'glyphOrder latin-1外 -> make_plan TH070',
        lambda f: setattr(f, 'glyphOrder', ['.notdef', 'H', 'あ']),
        'glyphOrder', 'latin-1')

    # --- post.glyphOrder 一時属性 (font 未キャッシュ) ---
    for label, value, needle in (
            ('重複', ['.notdef', 'H', 'H'], '重複'),
            ('空名', ['.notdef', '', 'A'], '空'),
            ('切断', ['.notdef', 'H'], '件数'),
            ('過長', ['.notdef', 'H', 'A', 'X'], '件数'),
            ('文字列', 'abc', '列でなく'),
            ('非文字列要素', ['.notdef', 'H', 3], '列でなく'),
            ('256文字', ['.notdef', 'H', 'x' * 256], '255'),
            ('latin-1外', ['.notdef', 'H', 'あ'], 'latin-1')):
        expect_bad_temp(
            f'post.glyphOrder {label} -> make_plan TH070',
            value, 'post.glyphOrder', needle)
    for fmt in (1.0, 2.0, 4.0):
        expect_bad_temp(
            f'post形式{fmt} post.glyphOrder=None '
            '-> make_plan TH070',
            None, 'post.glyphOrder=None', fmt=fmt)
    for fmt in (2.0, 3.0):
        expect_bad_temp(
            f'post形式{fmt} post.glyphOrder削除 '
            '-> make_plan TH070',
            None, 'post.glyphOrder', fmt=fmt, delete=True)
    expect_bad_temp(
        'post形式3.0 post.glyphOrder重複 -> make_plan TH070',
        ['.notdef', 'H', 'H'], 'post.glyphOrder', '重複', fmt=3.0)
    expect_bad_temp(
        'post形式3.0 post.glyphOrder切断 -> make_plan TH070',
        ['.notdef', 'H'], 'post.glyphOrder', '件数', fmt=3.0)

    # --- 他入口でも TH070 ---
    for label, mutate in (
            ('glyphOrder重複',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'H'])),
            ('glyphOrder=None',
             lambda f: setattr(f, 'glyphOrder', None))):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            mutate(font)
            expect_th070(f'{label} -> plan_bases TH070',
                         lambda: mp.plan_bases(
                             font, mp.ModifyConfig(), False),
                         'glyphOrder')
            expect_th070(f'{label} -> generate_payload TH070',
                         lambda: gen.generate_payload(
                             font, mp.ModifyConfig(), gen.Program()),
                         'glyphOrder')
            expect_th070(f'{label} -> program_from_source TH070',
                         lambda: srcmod.program_from_source(
                             font, GLYPH_SRC),
                         'glyphOrder')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        delattr(font['post'], 'glyphOrder')
        expect_th070('post.glyphOrder削除 -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     'post.glyphOrder')
        expect_th070('post.glyphOrder削除 '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     'post.glyphOrder')
        expect_th070('post.glyphOrder削除 '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     'post.glyphOrder')

    # --- make_plan 後破壊・make_plan 迂回でも部分変更前 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font.glyphOrder = ['.notdef', 'H', 'H']
        before = set(font.keys())
        expect_th070('make_plan後 glyphOrder重複 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     'glyphOrder', '重複')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font.glyphOrder = None
        before = set(font.keys())
        expect_th070('make_plan迂回 glyphOrder=None '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     'glyphOrder=None')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり ---
    for label, mutate, expected in (
            ('tuple正常',
             lambda f: setattr(f, 'glyphOrder',
                               ('.notdef', 'H', 'A')),
             ['.notdef', 'H', 'A']),
            ('255文字名',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'x' * 255]),
             ['.notdef', 'H', 'x' * 255]),
            ('latin-1非ASCII名',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'é']),
             ['.notdef', 'H', 'é']),
            ('空白名',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', ' ']),
             ['.notdef', 'H', ' ']),
            ('記号名',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'A/B']),
             ['.notdef', 'H', 'A/B']),
            ('#連番名',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'H#1']),
             ['.notdef', 'H', 'H#1']),
            ('改名X (glyf未実体化)',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'X']),
             ['.notdef', 'H', 'X']),
            ('mapping付け替え256文字内部名',
             lambda f: (f['post'].mapping.update({'x' * 256: 'A'}),
                        setattr(f, 'glyphOrder',
                                ['.notdef', 'H', 'x' * 256])),
             ['.notdef', 'H', 'A']),
            ('mapping付け替えlatin-1外内部名',
             lambda f: (f['post'].mapping.update({'あ': 'A'}),
                        setattr(f, 'glyphOrder',
                                ['.notdef', 'H', 'あ'])),
             ['.notdef', 'H', 'A']),
            ('キャッシュ済み post.glyphOrder残存',
             lambda f: setattr(f['post'], 'glyphOrder', ['x']),
             ['.notdef', 'H', 'A'])):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            mutate(font)
            got = full_roundtrip(td, font)
            check(f'glyphOrder {label} -> 受理・出力保持',
                  got.getGlyphOrder() == expected,
                  f"({got.getGlyphOrder()})")
    # compiler94 追随: 形式3.0 の256文字内部名は cmap から
    # 再導出される名と食い違い保存時に黙って化けるため
    # TH070 になった (旧期待は受理・A へ化けて保持)。
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['post'].formatType = 3.0
        font.glyphOrder = ['.notdef', 'H', 'x' * 256]
        expect_th070('post形式3.0 256文字内部名 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'post 形式3.0', '再導出')
    # 形式3.0 の一時属性 None は正常な一時状態。
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        font['post'].formatType = 3.0
        font['post'].glyphOrder = None
        got = full_roundtrip(td, font)
        check('post形式3.0 post.glyphOrder=None -> 受理',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        font['post'].formatType = 3.0
        font['post'].glyphOrder = ['.notdef', 'H', 'A']
        got = full_roundtrip(td, font)
        check('post形式3.0 post.glyphOrder列 -> 受理',
              got.getGlyphOrder() == ['.notdef', 'H', 'A'])
    # lazy 未キャッシュは生 post から導出 (実体化しない)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_glyph_order(font)
        check('lazy 検査で post・hmtx 実体化なし',
              font.tables.get('post') is None
              and font.tables.get('hmtx') is None)
        got = full_roundtrip(td, font)
        check('lazy 正常入力 -> 受理・グリフ名保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'A'])
    # 生 post の重複 PostScript 名は '#連番' + mapping で
    # 一意化して導出される既存受理 (実フォントに実在)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        h_index = standardGlyphOrder.index('H')
        path = str(Path(td) / 'in.ttf')
        Path(path).write_bytes(patch_table(
            Path(base).read_bytes(), 'post',
            writes=[(34 + 2 * 2, '>H', h_index)]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)
        check('ファイル post重複PS名 -> 受理・#連番で保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'H#1']
              and got.getBestCmap() == {0x41: 'H#1', 0x48: 'H'},
              f"({got.getGlyphOrder()}, {got.getBestCmap()})")
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        got = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> グリフ名保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'A'])

    # --- stub 単体 ---
    check('stub lazy (post未実体化) -> 受理',
          mp._check_glyph_order({}) is None)
    check('stub 正常 glyphOrder -> 受理',
          mp._check_glyph_order(SimpleNamespace(
              tables={}, glyphOrder=['.notdef', 'H'])) is None)
    expect_th070('stub glyphOrder重複 -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={}, glyphOrder=['H', 'H'])),
                 'glyphOrder', '重複')
    expect_th070('stub glyphOrder空名 -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={}, glyphOrder=[''])),
                 'glyphOrder', '空')
    expect_th070('stub glyphOrder=None -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={}, glyphOrder=None)),
                 'glyphOrder=None')
    check('stub post形式3.0 一時属性None -> 受理',
          mp._check_glyph_order({'post': SimpleNamespace(
              formatType=3.0, glyphOrder=None)}) is None)
    expect_th070('stub post形式2.0 一時属性None -> TH070',
                 lambda: mp._check_glyph_order(
                     {'post': SimpleNamespace(
                         formatType=2.0, glyphOrder=None)}),
                 'post.glyphOrder=None')
    expect_th070('stub post一時属性欠落 -> TH070',
                 lambda: mp._check_glyph_order(
                     {'post': SimpleNamespace(formatType=2.0)}),
                 'post.glyphOrder')
    expect_th070('stub post一時属性重複 -> TH070',
                 lambda: mp._check_glyph_order(
                     {'post': SimpleNamespace(
                         formatType=2.0,
                         glyphOrder=['H', 'H'])}),
                 'post.glyphOrder', '重複')

    # --- 実フォント ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} glyphOrder検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_glyph_order(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('hmtx') is None)
        order = font.getGlyphOrder()
        mp._check_glyph_order(font)
        check(f'{label} glyphOrder正常・実体化なし',
              unmaterialized
              and len(order) == font['maxp'].numGlyphs
              and len(set(order)) == len(order)
              and '' not in order,
              f'(numGlyphs={len(order)})')
    if Path(LIBERATION_SERIF).is_file():
        font = TTFont(LIBERATION_SERIF, recalcBBoxes=False)
        order = font.getGlyphOrder()
        extra = font['post'].extraNames
        check('LiberationSerif 重複PS名は#連番+mappingで保持',
              len(extra) != len(set(extra))
              and len(set(order)) == len(order)
              and any('#' in name for name in order)
              and mp._check_glyph_order(font) is None)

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
