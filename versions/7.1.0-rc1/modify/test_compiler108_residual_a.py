#!/usr/bin/env python3
"""compiler108 系統A: 対象限定入口の対象グリフ展開境界是正。

残FAIL「glyph_point_count の輪郭数-2以下と lazy 形の
maxp・head 欠落時のグリフ順導出未捕捉 KeyError」を是正
した。実測 (是正前、3グリフ合成フォント .notdef/H/A
(H 4点・A 8点、head.yMax=1234 と H 輪郭 ymax=1400 を
区別。構築形・reader 残存形・lazy 形と WOFF 読込形):
glyph_point_count は対象グリフの輪郭数-2以下が属性形で
点数を黙って受理し、未展開 data 形で未捕捉
IndexError/ValueError となった (extract_outline・
cap_height_ref・全入口は既に TH070)。グリフ順は lazy 形の
maxp 欠落で未捕捉 KeyError、文字列 glyphOrder では
別グリフ (A) の点数8を黙って受理し、None・int・
非文字列要素でも未捕捉例外か別文面だった。対象グリフの
展開は glyph_point_count・extract_outline・cap_height_ref
とも lazy/WOFF 形で展開に要る head・loca 欠落、グリフ
実体が str/int 等、切断・破損 data、cap の複合構成先
欠落で未捕捉 KeyError/AttributeError/struct.error と
なった。未知版 OS/2 の生バイト保持等、意味が定まる
保持形は今回の対象にしていない (残FAILとして維持)。

是正は、対象限定入口が結果の決定に必要な対象グリフ構造
(輪郭数-2以下、グリフ順の導出、対象グリフの展開) だけを
既存コード TH070 (新規診断なし。輪郭数とグリフ順は
extract_outline・resolve_glyph と同一文面) で止めること
である。対象外グリフの輪郭数-2以下、複合の 0 点
(構成先欠落を含む) と TH032、空グリフの 0 点・TH069・
cap フォールバック、非整数の numberOfContours 属性、
順長と maxp.numGlyphs の不一致 (分母は順長)、展開済み形の
head・loca・maxp 欠落、結果に不要なテーブルの欠落・
実体 None、WOFF 読込形・lazy 未実体化の既存受理は
維持する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜107 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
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
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
NOTO_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)],
          [(300, 100), (300, 600), (700, 600), (700, 100)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT_H), ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])


def expect_code(label, fn, code, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == code
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='constructed'):
    """form: constructed (reader なし) / reader (実体化済み・
    reader 残存) / lazy (未実体化) / woff・woff-lazy。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form in ('woff', 'woff-lazy'):
        font = TTFont(base, recalcBBoxes=False)
        font.flavor = 'woff'
        woff = str(Path(td) / 'base.woff')
        font.save(woff)
        font = TTFont(woff, lazy=(form == 'woff-lazy'),
                      recalcBBoxes=False)
    elif form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
    else:
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        font['head'].yMax = 1234
        if form == 'constructed':
            font.reader = None
    mutate(font)
    return font


def drop(*tags):
    def mutate(font):
        for tag in tags:
            del font[tag]
    return mutate


def entity_none(*tags):
    def mutate(font):
        for tag in tags:
            font.tables[tag] = None
    return mutate


def set_contour_attr(name, value):
    return lambda f: setattr(
        f['glyf'].glyphs[name], 'numberOfContours', value)


def set_contour_data(name, value, attr='delete'):
    def mutate(font):
        glyph = font['glyf'].glyphs[name]
        data = glyph.compile(font['glyf'])
        glyph.data = struct.pack('>h', value) + data[2:]
        if attr == 'delete':
            if hasattr(glyph, 'numberOfContours'):
                delattr(glyph, 'numberOfContours')
        else:
            glyph.numberOfContours = attr
    return mutate


def main() -> int:
    forms = ('constructed', 'reader', 'lazy')
    form_label = {'constructed': '構築形', 'reader': 'reader残存形',
                  'lazy': 'lazy形', 'woff': 'WOFF形',
                  'woff-lazy': 'WOFF lazy形'}

    # --- 正常形は全形で従来どおり受理する ---
    for form in forms + ('woff', 'woff-lazy'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, form=form)
            check(f'正常 {form_label[form]} point 8・4・8点',
                  mp.glyph_point_count(font, 0) == 8
                  and mp.glyph_point_count(font, 1) == 4
                  and mp.glyph_point_count(font, 2) == 8)
            check(f'正常 {form_label[form]} extract・cap 受理',
                  gen.extract_outline(font, 1)[0] == RECT_H
                  and gen.cap_height_ref(font) == 1400)

    # --- 輪郭数-2以下: 属性形・data 形とも TH070 ---
    # (是正前は属性形が点数を黙って受理、data 形が未捕捉例外)
    for value in (-2, -3, -32768):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_contour_attr('H', value))
            expect_code(
                f'輪郭数属性{value} point -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, f"gid=1 のグリフ 'H' の輪郭数 {value} が")
    for form in forms:
        for value in (-2, -3):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(
                    td, set_contour_data('H', value), form=form)
                expect_code(
                    f'輪郭数data{value} {form_label[form]} '
                    'point -> TH070',
                    lambda font=font: mp.glyph_point_count(font, 1),
                    mp.TH070, f"輪郭数 {value} が -2以下")
    # data と属性のどちらかが -2以下なら止める (extract と同形)。
    for label, mutate in (
            ('data-2・属性1', set_contour_data('H', -2, attr=1)),
            ('data1・属性-2', set_contour_data('H', 1, attr=-2))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_code(f'{label} point -> TH070',
                        lambda font=font:
                            mp.glyph_point_count(font, 1),
                        mp.TH070, '輪郭数 -2 が -2以下')
    # extract・cap の既存 TH070 は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_contour_attr('H', -2))
        expect_code('輪郭数属性-2 extract -> TH070 (維持)',
                    lambda: gen.extract_outline(font, 1),
                    mp.TH070, '輪郭数 -2 が -2以下')
        expect_code('輪郭数属性-2 cap -> TH070 (維持)',
                    lambda: gen.cap_height_ref(font),
                    mp.TH070, '輪郭数 -2 が -2以下')
    # 全入口 (make_plan) の既存 TH070 も維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_contour_attr('H', -2))
        expect_code('輪郭数属性-2 make_plan -> TH070 (維持)',
                    lambda: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    mp.TH070, '輪郭数 -2')
    # 対象外グリフの輪郭数-2以下は結果に不要で既存受理。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_contour_attr('A', -2))
        check('対象外A輪郭数-2 point gid=1 -> 受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 4)
        expect_code('対象A輪郭数-2 point gid=2 -> TH070',
                    lambda: mp.glyph_point_count(font, 2),
                    mp.TH070, "gid=2 のグリフ 'A' の輪郭数 -2 が")
    # 非整数・-1・0・過大の属性形は extract と同じく既存受理。
    for value in (True, 1.5, 'x', None, -1, 0, 2):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_contour_attr('H', value))
            check(f'輪郭数属性{value!r} point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)

    # --- グリフ順導出不能は TH070 ---
    # (是正前は lazy maxp 欠落で未捕捉 KeyError、文字列順で
    # 別グリフ A の点数8を黙って受理)
    for form in ('lazy', 'woff-lazy'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop('maxp'), form=form)
            expect_code(
                f'{form_label[form]} maxp欠落 point -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, 'glyphOrder を導出できず')
    for label, order in (("文字列'HA.'", 'HA.'), ('None', None),
                         ('int', 123), ('dict', {}),
                         ('非文字列要素', ['.notdef', 1, 'A']),
                         ('None要素', ['.notdef', None, 'A'])):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f, o=order: setattr(f, 'glyphOrder', o))
            expect_code(f'glyphOrder={label} point -> TH070',
                        lambda font=font:
                            mp.glyph_point_count(font, 1),
                        mp.TH070,
                        'glyphOrder がグリフ名の列でなく')
    # resolve_glyph の既存 TH070 は同一文面で維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f, 'glyphOrder', 'HA.'))
        expect_code("glyphOrder=文字列 resolve -> TH070 (維持)",
                    lambda: mp.resolve_glyph(font, gid=1),
                    mp.TH070, 'glyphOrder がグリフ名の列でなく')
    # tuple・短い順・余分な末尾・重複は分母=順長の既存受理。
    for label, order in (('tuple', ('.notdef', 'H', 'A')),
                         ('短い順', ['.notdef', 'H']),
                         ('余分な末尾', ['.notdef', 'H', 'A', 'X']),
                         ('重複', ['H', 'H', 'A'])):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f, o=order: setattr(f, 'glyphOrder', o))
            check(f'glyphOrder={label} point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    # 診断優先順: glyf 欠落 TH070、グリフ順 TH070、gid TH071。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('glyf'))
        font.glyphOrder = 'HA.'
        expect_code('glyf欠落+順不正 point -> glyf TH070 が先',
                    lambda: mp.glyph_point_count(font, 1),
                    mp.TH070, '必須テーブル glyf がない')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f, 'glyphOrder', 'HA.'))
        expect_code('順不正+gid=99 point -> 順 TH070 が先',
                    lambda: mp.glyph_point_count(font, 99),
                    mp.TH070, 'glyphOrder がグリフ名の列でなく')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        expect_code('正常形 gid=99 point -> TH071 (維持)',
                    lambda: mp.glyph_point_count(font, 99),
                    mp.TH071, 'が範囲外')

    # --- 対象グリフ展開不能は TH070 (3入口同境界) ---
    # (是正前は未捕捉 KeyError/AttributeError/struct.error)
    entries = (('point', lambda f: mp.glyph_point_count(f, 1)),
               ('extract', lambda f: gen.extract_outline(f, 1)),
               ('cap', lambda f: gen.cap_height_ref(f)))
    for form in ('lazy', 'woff-lazy'):
        for tag in ('head', 'loca'):
            for label, fn in entries:
                with tempfile.TemporaryDirectory() as td:
                    font = make_font(td, drop(tag), form=form)
                    expect_code(
                        f'{form_label[form]} {tag}欠落 {label} '
                        '-> TH070',
                        lambda font=font, fn=fn: fn(font),
                        mp.TH070, "グリフ 'H' を展開できず")
    # 展開済み形の head・loca・maxp 欠落は既存受理を維持する。
    for tag in ('head', 'loca', 'maxp'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag))
            check(f'構築形 {tag}欠落 point・extract・cap 受理',
                  mp.glyph_point_count(font, 1) == 4
                  and gen.extract_outline(font, 1)[0] == RECT_H
                  and gen.cap_height_ref(font) == 1400)
    # lazy 形でも実体 None は reader から復活して既存受理。
    for tag in ('head', 'loca', 'maxp'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none(tag), form='lazy')
            check(f'lazy {tag}実体None point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    # グリフ実体がグリフでない形。
    for label, value in (('str', 'x'), ('int', 123),
                         ('list', []), ('dict', {}),
                         ('object', object())):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f, v=value:
                    f['glyf'].glyphs.__setitem__('H', v))
            expect_code(f'グリフ実体={label} point -> TH070',
                        lambda font=font:
                            mp.glyph_point_count(font, 1),
                        mp.TH070, "グリフ 'H' を展開できず")
    for label, fn in entries[1:]:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: f['glyf'].glyphs.__setitem__('H', 'x'))
            expect_code(f'グリフ実体=str {label} -> TH070',
                        lambda font=font, fn=fn: fn(font),
                        mp.TH070, "グリフ 'H' を展開できず")
    # 切断・破損 data。
    for label, data in (
            ('1byte', b'\x00'),
            ('headerのみ', struct.pack('>hhhhh', 1, 0, 0, 100, 100)),
            ('garbage', b'\xff' * 20)):
        def mutate(font, data=data):
            glyph = font['glyf'].glyphs['H']
            glyph.data = data
            for attr in ('numberOfContours', 'coordinates',
                         'endPtsOfContours', 'flags', 'components'):
                if hasattr(glyph, attr):
                    delattr(glyph, attr)
        for entry_label, fn in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_code(
                    f'data {label} {entry_label} -> TH070',
                    lambda font=font, fn=fn: fn(font),
                    mp.TH070, "グリフ 'H' を展開できず")
    # 空 data は空グリフとして既存境界を維持する。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            glyph = font['glyf'].glyphs['H']
            glyph.data = b''
            for attr in ('numberOfContours', 'coordinates',
                         'endPtsOfContours', 'flags', 'components'):
                if hasattr(glyph, attr):
                    delattr(glyph, attr)
        font = make_font(td, mutate)
        check('data空 point -> 0点受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 0)
        expect_code('data空 extract -> TH069 (維持)',
                    lambda: gen.extract_outline(font, 1),
                    'TH069', '輪郭数0')
        check('data空 cap -> head.yMax フォールバック (既存境界)',
              gen.cap_height_ref(font) == 1234)

    # --- 複合・空グリフの既存境界 ---
    def make_composite(comp):
        def mutate(font):
            glyph = Glyph()
            glyph.numberOfContours = -1
            component = GlyphComponent()
            component.glyphName = comp
            component.x = 0
            component.y = 0
            component.flags = 0x0004 | 0x0002
            glyph.components = [component]
            font['glyf'].glyphs['H'] = glyph
        return mutate
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, make_composite('A'))
        check('複合H->A point -> 0点受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 0)
        expect_code('複合H->A extract -> TH032 (維持)',
                    lambda: gen.extract_outline(font, 1),
                    'TH032', '複合グリフ')
        check('複合H->A cap -> 展開ymax 700 受理 (既存境界)',
              gen.cap_height_ref(font) == 700)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, make_composite('ZZZ'))
        check('複合H->欠落 point -> 0点受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 0)
        expect_code('複合H->欠落 extract -> TH032 (維持)',
                    lambda: gen.extract_outline(font, 1),
                    'TH032', '複合グリフ')
        expect_code('複合H->欠落 cap -> TH070',
                    lambda: gen.cap_height_ref(font),
                    mp.TH070, "グリフ 'H' を展開できず")
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, []), ('A', 0x41, RECT_A)],
                      [1000, 1000], lsbs=[100, 200])
        font = TTFont(base, recalcBBoxes=False)
        font['head'].yMax = 1234
        check('空H point -> 0点受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 0)
        expect_code('空H extract -> TH069 (維持)',
                    lambda: gen.extract_outline(font, 1),
                    'TH069', '輪郭数0')
        check('空H cap -> head.yMax フォールバック (既存境界)',
              gen.cap_height_ref(font) == 1234)

    # --- 不要テーブルの欠落・実体 None の既存受理は維持 ---
    for tag in ('cmap', 'post', 'hmtx'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag))
            check(f'{tag}欠落 point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    for tag in ('cmap', 'post'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag), form='lazy')
            check(f'lazy {tag}欠落 point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    for tag in ('cmap', 'post', 'GSUB'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none(tag))
            check(f'{tag}実体None point -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} point・extract・cap '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap() or {}
        order = font.getGlyphOrder()
        gid = order.index(best[0x48])
        check(f'{label} point・extract・cap (H) 受理',
              mp.glyph_point_count(font, gid) > 0
              and len(gen.extract_outline(font, gid)[0]) > 0
              and gen.cap_height_ref(font) > 0,
              f"(numGlyphs={len(order)})")
    if Path(NOTO_EMOJI).is_file():
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        expect_code('NotoColorEmoji (glyf無し) point -> TH070 (維持)',
                    lambda: mp.glyph_point_count(font, 1),
                    mp.TH070, '必須テーブル glyf がない')

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_H)],
                      [1000, 1000], lsbs=[100, 100])
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        digest = hashlib.sha256(
            Path(out).read_bytes()).hexdigest()
        check('合成正常入力 modify_source 出力バイト不変',
              digest.startswith('673015a6643118e7'),
              f'({digest[:16]}…)')
    if Path(DEJAVU).is_file():
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            digest = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check('DejaVuSans Modify Align 出力バイト不変',
                  digest.startswith('a44655de8212'),
                  f'({digest[:12]}…)')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
