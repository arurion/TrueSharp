#!/usr/bin/env python3
"""compiler109 系統A: テーブルとして読めない実体の全入口統一。

残FAIL「必須テーブル内容の構造不正全般の残り」のうち、
compiler103 が止めた実体 None の次に残っていた、None で
ないがテーブルとして読めない実体を是正した。実測 (是正前、
3グリフ合成フォントの構築形・reader 残存形・lazy 形):
GSUB・GPOS・GDEF・FFTM・STAT・BASE・hdmx・未知タグ等の
実体が str/int/list/dict/object/bytes/bool の形と、name
実体が int/list/dict/object/bytes/bool の形 (names 欄が
無いため空テーブルとして素通りした) は plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し、保存時に未捕捉
AttributeError となった。prep・fpgm・cvt・DSIG の同形は
入口により未捕捉 AttributeError/TypeError か受理に
分かれた。DefaultTable そのもので保持バイト列 data が
欠落・None・str/int/list の形 (任意タグ・GSUB・FFTM 等)
も全入口を受理し保存時に未捕捉例外となった。タグキーが
文字列でない・4文字でない・ASCII で表せない形も全入口を
受理し保存時に未捕捉例外となった。未知版 OS/2 の生
バイト保持等、意味が定まる保持形は今回の対象にしていない
(残FAILとして維持)。

是正は _check_table_entities を拡張し (既存コード TH070、
新規診断なし)、実 TTFont の実体化済みテーブルについて
タグキーと実体の形を全入口で判定することである。実在
フォントの実体化済みテーブルは全て DefaultTable の
サブクラスであり、未知タグの正当な保持形は DefaultTable
＋バイト列 data であるため、これらと compile を持つ
構築形 (保存でバイト列になる既存受理。戻り値の形は
残FAIL。compiler112 で compile 上書き/構築形は TH070 と
し、本スイートの旧期待3件は追随した)・GlyphOrder
疑似テーブル項目・stub 形 (辞書形と
TTFont でない tables 形)・lazy 未実体化・extract_outline・
cap_height_ref・glyph_point_count の対象限定受理は維持
する。実体 None の既存文面・優先順は変えない。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜
108 と一致)。システムフォントの誤拒否0確認は報告参照。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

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
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]
# 代表タグ: 保持系・命令系・署名・未知タグ・name を含む。
TAGS = ('GSUB', 'GPOS', 'GDEF', 'FFTM', 'STAT', 'BASE',
        'hdmx', 'XYZW', 'prep', 'fpgm', 'cvt ', 'DSIG', 'name')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT_H), ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='constructed'):
    """form: constructed (reader なし) / reader (実体化済み・
    reader 残存) / lazy (未実体化へ実体を置く)。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
    else:
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        if form == 'constructed':
            font.reader = None
    mutate(font)
    return font


def set_entity(tag, value):
    return lambda f: f.tables.__setitem__(tag, value)


class DuckTable:
    """compile でバイト列になる構築形 (compiler112 で TH070)。"""

    def __init__(self, data):
        self.data = data

    def compile(self, font):
        return self.data


class SubTable(DefaultTable):
    def compile(self, font):
        return b'\x00\x02\x00\x00'


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td),
                            mp.ModifyConfig(), mp.Payload())
    entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
        ('generate_payload',
         lambda font: gen.generate_payload(
             font, mp.ModifyConfig(), gen.Program())),
        ('program_from_source',
         lambda font: srcmod.program_from_source(
             font, GLYPH_SRC)),
    )

    # --- 正常形は全入口で従来どおり受理する ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            try:
                entry(font)
                accepted = True
            except Exception:
                accepted = False
            check(f'正常形 構築形 -> {entry_label} 受理', accepted)

    # --- テーブルでない実体: 代表13タグ全て全入口で TH070 ---
    # (是正前は GSUB 等・name が全入口受理・保存時未捕捉例外、
    # prep/fpgm/cvt/DSIG は入口により未捕捉例外か受理)
    for tag in TAGS:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, 'x'))
                expect_th070(
                    f'{tag}実体=str 構築形 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体がテーブルでなく')
    # 実体の型の変種 (GSUB・name)。
    for tag in ('GSUB', 'name'):
        for label, value in (('int', 123), ('list', []),
                             ('dict', {}), ('object', object()),
                             ('bytes', b'ab'), ('bool', True),
                             ('float', 1.5), ('tuple', (1,))):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, value))
                expect_th070(
                    f'{tag}実体={label} -> make_plan TH070',
                    lambda font=font: mp.make_plan(
                        font, mp.ModifyConfig(), mp.Payload()),
                    f'テーブル {tag} の実体がテーブルでなく')
    # reader 残存形・lazy 形も同一境界 (生バイト列から復活
    # させない)。
    for tag in ('GSUB', 'name', 'prep'):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, 'x'),
                                 form='reader')
                expect_th070(
                    f'{tag}実体=str reader残存 -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体がテーブルでなく')
                check(f'{tag}実体=str reader残存 -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables[tag] == 'x')
    for tag in ('GSUB', 'name'):
        for entry_label, entry in (entries[0], entries[1]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, 'x'),
                                 form='lazy')
                expect_th070(
                    f'{tag}実体=str lazy -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体がテーブルでなく')

    # --- DefaultTable 保持 data の欠落・型不正は TH070 ---
    # (是正前は全入口受理・保存時未捕捉例外)
    def default_table(tag, data='missing'):
        table = DefaultTable(tag)
        if data != 'missing':
            table.data = data
        return table

    for label, data, needle in (
            ('data欠落', 'missing', '保持バイト列 data がなく'),
            ('data=None', None, '保持バイト列 data がなく'),
            ('data=str', 'ab', '保持バイト列 data がバイト列でなく'),
            ('data=int', 3, '保持バイト列 data がバイト列でなく'),
            ('data=list', [1], '保持バイト列 data がバイト列でなく')):
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(
                    td, set_entity('XYZW',
                                   default_table('XYZW', data)))
                expect_th070(
                    f'XYZW DefaultTable {label} -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'テーブル XYZW の', needle)
    for tag in ('GSUB', 'FFTM'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag,
                                            default_table(tag)))
            expect_th070(
                f'{tag} DefaultTable data欠落 -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル {tag} の保持バイト列 data がなく')

    # --- タグキーの不正は TH070 ---
    # (是正前は全入口受理・保存時未捕捉例外)
    for label, tag, needle in (
            ('intキー', 123, '4文字の文字列でなく'),
            ('3文字', 'XYZ', '4文字の文字列でなく'),
            ('5文字', 'XYZW5', '4文字の文字列でなく'),
            ('bytesキー', b'XYZW', '4文字の文字列でなく'),
            ('非ASCII', 'あいうえ', 'ASCII で表せず')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, 'x'))
            expect_th070(
                f'タグキー{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'テーブルタグ', needle)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('XYZ', default_table('XYZ', b'ab')))
        expect_th070(
            'タグキー3文字・実体正常 -> make_plan TH070',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            'テーブルタグ', '4文字の文字列でなく')

    # --- 優先順・既存文面は維持する ---
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font.tables['GSUB'] = 'x'
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('GSUB実体=str+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB', None))
        expect_th070('GSUB実体None -> make_plan は既存文面 (維持)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル GSUB の実体が None')
    for tag in ('kern', 'name'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, None))
            expect_th070(
                f'{tag}実体None -> make_plan は既存文面 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'{tag} テーブルが構造として読めない',
                'テーブル実体が None である')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GlyphOrder', None))
        expect_th070('GlyphOrder実体None -> make_plan TH070 (維持)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル GlyphOrder の実体が None')
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB', 'x'))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('GSUB実体=str -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'テーブル GSUB の実体がテーブルでなく')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['GSUB'] == 'x')

    # --- 正当な保持形・既存受理は維持する ---
    # 未知タグの DefaultTable＋バイト列 data は保存・再読込で
    # 同じ内容になる。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('XYZW', default_table('XYZW', b'ab')))
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        check('XYZW DefaultTable data=bytes -> 保存・再読込で保持',
              TTFont(out)['XYZW'].data == b'ab')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('XYZW',
                           default_table('XYZW', bytearray(b'ab'))))
        check('XYZW DefaultTable data=bytearray -> make_plan 受理',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('zzzz',
                                        default_table('zzzz', b'ab')))
        check('未知タグzzzz DefaultTable data=bytes -> '
              'make_plan 受理',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('\x00\x01\x02\x03',
                           default_table('\x00\x01\x02\x03', b'ab')))
        check('制御文字タグ DefaultTable data=bytes -> '
              'make_plan 受理 (既存境界)',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    # DefaultTable サブクラス・compile を持つ構築形。
    # compiler112 追随: compile 上書き/構築形は TH070。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('XYZW', SubTable('XYZW')))
        expect_th070('XYZW DefaultTableサブクラスcompile上書き -> '
                     'make_plan TH070 (compiler112)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル XYZW の compile が上書きされており')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('XYZW',
                                        DuckTable(b'\x00\x01\x00\x00')))
        expect_th070('XYZW compile構築形 -> make_plan TH070 '
                     '(compiler112)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル XYZW の実体がテーブルでなく')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('XYZW',
                                        DuckTable(bytearray(b'ab'))))
        expect_th070('XYZW compile構築形 bytearray -> make_plan '
                     'TH070 (compiler112)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル XYZW の実体がテーブルでなく')
    # 上書きのない DefaultTable サブクラス＋data は受理維持。
    class PlainSubTable(DefaultTable):
        pass
    with tempfile.TemporaryDirectory() as td:
        table = PlainSubTable('XYZW')
        table.data = b'\x00\x02\x00\x00'
        font = make_font(td, set_entity('XYZW', table))
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        check('XYZW DefaultTableサブクラス上書きなし -> '
              '保存・再読込で保持',
              TTFont(out)['XYZW'].data == b'\x00\x02\x00\x00')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GlyphOrder', 'x'))
        check('GlyphOrder実体=str -> make_plan 受理 (既存境界)',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    # stub 形は実体 None の既存境界だけを維持する。
    check('stub 辞書形 GSUB値None -> 本判定受理 (維持)',
          mp._check_table_entities({'GSUB': None}) is None)
    check('stub tables形 GSUB実体object -> 本判定受理 (維持)',
          mp._check_table_entities(SimpleNamespace(
              tables={'GSUB': object()})) is None)
    expect_th070('stub tables形 GSUB実体None -> 本判定 TH070 (維持)',
                 lambda: mp._check_table_entities(SimpleNamespace(
                     tables={'GSUB': None})),
                 'テーブル GSUB の実体が None')
    check('stub tablesなし -> 本判定受理 (既存判定へ委譲)',
          mp._check_table_entities(SimpleNamespace()) is None)
    # lazy 未実体化は本判定で実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check('lazy 未実体化 -> 本判定受理・テーブル未実体化',
              'cmap' not in font.tables
              and 'hmtx' not in font.tables)
        check('lazy 正常形 -> plan_bases 受理・cmap/hmtx未実体化',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None
              and 'cmap' not in font.tables
              and 'hmtx' not in font.tables)
    # 対象限定入口は対象外テーブルの実体不正を受理する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('GSUB', 'x'))
        check('GSUB実体=str -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('GSUB実体=str -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('GSUB実体=str -> glyph_point_count 受理 (既存境界)',
              mp.glyph_point_count(font, 1) == 4)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        check('正常形 -> open_input 受理',
              mp.open_input(base) is not None)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            if tag != 'GlyphOrder':
                _table = font[tag]
        mp._check_table_entities(font)
        check(f'{label} 全テーブル実体化・本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    if Path(NOTO_EMOJI).is_file():
        expect_th070('NotoColorEmoji (glyf無し) -> open_input TH070',
                     lambda: mp.open_input(NOTO_EMOJI),
                     '必須テーブル glyf がない')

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
