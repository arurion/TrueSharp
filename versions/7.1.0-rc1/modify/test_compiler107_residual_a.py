#!/usr/bin/env python3
"""compiler107 系統A: cmap 実体構造不正の対象限定入口是正。

残FAIL「cmap 実体構造不正 (cmap.tables=None 等) の
対象限定入口 (cap_height_ref・resolve_glyph の unicode
指定等) の境界」を是正した。実測 (是正前、3グリフ合成
フォント .notdef/H/A、head.yMax=1234 と H 輪郭 ymax=1400
を区別。構築形・reader 残存形・lazy 形と WOFF 読込形):
cmap.tables が None・str・int・[None] の形は cap_height_ref・
resolve_glyph(unicode)・source._name_to_cp で未捕捉
TypeError/AttributeError、tables={}・選択サブテーブルの
cmap=None/[]・platformID/platEncID が文字列/None の形は
Unicode cmap 不在として黙って head.yMax フォールバックや
TH071 へ落ち、cmap 実体 None は reader 残存形・WOFF 形で
resolve_glyph/_name_to_cp が生バイト列から黙って復活して
受理し、cmap 欠落・実体が str/int/list/dict の形・選択
サブテーブルの未展開 data 破損・lazy 生 cmap の記録破損・
対象コードの参照先欠落 (order.index) は未捕捉例外だった。
未知版 OS/2 の生バイト保持は意味が定まる保持形のため
今回の対象にしていない (残FAILとして維持)。

是正は _best_unicode_cmap を新設し、対象限定入口が結果の
決定に必要な cmap 実体構造 (存在・実体 None でないこと、
サブテーブル列、全サブテーブルの platform 欄による最良
サブテーブル選択の証明、選択サブテーブルの cmap 辞書、
対象コードの参照先) だけを既存コード TH070 (新規診断
なし。全入口の cmap 検査と同境界・ほぼ同文面) で止める
ことである。Unicode cmap 不在 (空 cmap・Mac/symbol・
形式14のみ) の cap フォールバック・resolve TH071・
_name_to_cp 単文字フォールバック、選択されないサブ
テーブルや対象外コードの破損、形式・版数等の無関係な欄、
tables の tuple 形、gid/name のみ指定・extract_outline・
glyph_point_count の cmap 不要求、WOFF 読込形・lazy
未実体化の既存受理は維持する。DefaultTable 生 cmap
(全入口が受理する構築形) は展開して受理する。非整数・
範囲外の unicode_cp は gid と同形に TH071 とする。
正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜106 と一致)。システム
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable  # noqa: E402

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
# 合成フォントの cmap は tables[0]=(3,1)形式4、
# tables[1]=(3,10)形式12 (最良) の2件で、どちらも
# {0x41:'A', 0x48:'H'}。head.yMax=1234 へ変えて
# H 輪郭 ymax=1400 とフォールバックを区別する。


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
    reader 残存) / lazy (未実体化)。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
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


def entries(font):
    return (('cap', lambda: gen.cap_height_ref(font)),
            ('resolveU', lambda: mp.resolve_glyph(
                font, unicode_cp=0x48)),
            ('name2cp', lambda: srcmod._name_to_cp(font, 'H')))


def expect_all_th070(label, mutate, form='constructed', *needles):
    for entry_label, _fn in entries(None):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate, form=form)
            fn = dict(entries(font))[entry_label]
            expect_code(f'{label} -> {entry_label} TH070',
                        fn, mp.TH070, *needles)


def decompile_all(font):
    for sub in font['cmap'].tables:
        _cmap = sub.cmap


def main() -> int:
    forms = ('constructed', 'reader', 'lazy')
    form_label = {'constructed': '構築形', 'reader': 'reader残存形',
                  'lazy': 'lazy形'}

    # --- 正常形は全形で従来どおり受理 ---
    for form in forms:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, form=form)
            if form == 'lazy':
                font['head'].yMax = 1234
            check(f'正常 {form_label[form]} cap=1400・resolveU=1・'
                  'name2cp=72・gid/name受理',
                  gen.cap_height_ref(font) == 1400
                  and mp.resolve_glyph(font, unicode_cp=0x48) == 1
                  and srcmod._name_to_cp(font, 'H') == 0x48
                  and mp.resolve_glyph(font, gid=1) == 1
                  and mp.resolve_glyph(font, name='H') == 1)

    # --- cmap 欠落・実体 None は TH070 (是正前は resolve/
    # name2cp が未捕捉 KeyError、reader 残存の実体 None は
    # 黙って復活して受理。cap は compiler104 で TH070 済み) ---
    for form in forms:
        expect_all_th070(
            f'cmap欠落 {form_label[form]}',
            lambda f: f.__delitem__('cmap'), form,
            '必須テーブル cmap がない')
        expect_all_th070(
            f'cmap実体None {form_label[form]}',
            lambda f: f.tables.__setitem__('cmap', None), form,
            '必須テーブル cmap の実体が None')
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: f.tables.__setitem__('cmap', None),
                form=form)
            expect_code(
                f'cmap実体None {form_label[form]} resolveU TH070',
                lambda: mp.resolve_glyph(font, unicode_cp=0x48),
                mp.TH070, '実体が None')
            check(f'cmap実体None {form_label[form]} 拒否で復活なし',
                  font.tables.get('cmap') is None)

    # --- cmap 実体そのものの形不正は TH070 (是正前は
    # 未捕捉 AttributeError) ---
    for label, value in (('str', 'x'), ('int', 123),
                         ('list', []), ('dict', {}),
                         ('object', object())):
        expect_all_th070(
            f'cmap実体={label}',
            lambda f, v=value: f.tables.__setitem__('cmap', v),
            'constructed', 'cmap テーブルが構造として読めない')
    expect_all_th070(
        'cmap実体=str reader残存形',
        lambda f: f.tables.__setitem__('cmap', 'x'), 'reader',
        'cmap テーブルが構造として読めない')

    # --- cmap.tables の形不正は TH070 (是正前は未捕捉例外、
    # tables={} は黙ってフォールバック/TH071) ---
    for label, value in (('None', None), ('str', 'x'),
                         ('int', 123), ('{}', {}),
                         ('[None]', [None]), ('[str]', ['x'])):
        expect_all_th070(
            f'cmap.tables={label}',
            lambda f, v=value: setattr(f['cmap'], 'tables', v),
            'constructed', 'cmap')
    expect_all_th070(
        'cmap.tables削除',
        lambda f: delattr(f['cmap'], 'tables'),
        'constructed', 'cmap.tables が列でなく')
    expect_all_th070(
        'cmap.tables=None reader残存形',
        lambda f: setattr(f['cmap'], 'tables', None), 'reader',
        'cmap.tables が列でなく')
    # None 混入は位置によらず選択を証明できないため TH070
    # (是正前は末尾混入だけ黙って受理された)。
    expect_all_th070(
        'cmap.tables末尾None混入',
        lambda f: f['cmap'].tables.append(None),
        'constructed', 'platformID=なし')

    # --- 選択サブテーブルの cmap 形不正は TH070 (是正前は
    # None/[] が黙ってフォールバック/TH071、他は未捕捉) ---
    for label, value in (('None', None), ('str', 'x'),
                         ('list', []), ('int', 1)):
        expect_all_th070(
            f'選択サブテーブルcmap={label}',
            lambda f, v=value: setattr(
                f['cmap'].tables[1], 'cmap', v),
            'constructed', 'の cmap が辞書でなく')
    expect_all_th070(
        '選択サブテーブルcmap削除 (展開後)',
        lambda f: (decompile_all(f),
                   delattr(f['cmap'].tables[1], 'cmap')),
        'constructed', 'の cmap が辞書でなく')
    # 未展開 data の破損も選択サブテーブルでは TH070
    # (是正前は未捕捉 struct.error/AttributeError/
    # RecursionError)。
    for label, mutate in (
            ('data切断', lambda f: setattr(
                f['cmap'].tables[1], 'data', b'\x00\x00')),
            ('data空', lambda f: setattr(
                f['cmap'].tables[1], 'data', b'')),
            ('dataNone', lambda f: setattr(
                f['cmap'].tables[1], 'data', None)),
            ('data削除', lambda f: delattr(
                f['cmap'].tables[1], 'data'))):
        expect_all_th070(
            f'選択サブテーブル未展開{label}', mutate,
            'constructed', 'の cmap が辞書でなく')

    # --- platform 欄不正は選択を証明できず TH070 (是正前は
    # Unicode cmap 不在として黙ってフォールバック/TH071。
    # 低優先・Mac のみでも優先形を隠し得る) ---
    for label, mutate in (
            ('platformID文字列全', lambda f: [
                setattr(s, 'platformID', '3')
                for s in f['cmap'].tables]),
            ('platformID None全', lambda f: [
                setattr(s, 'platformID', None)
                for s in f['cmap'].tables]),
            ('platformID削除全', lambda f: [
                delattr(s, 'platformID')
                for s in f['cmap'].tables]),
            ('platEncID文字列全', lambda f: [
                setattr(s, 'platEncID', '1')
                for s in f['cmap'].tables]),
            ('platformID文字列低優先のみ', lambda f: setattr(
                f['cmap'].tables[0], 'platformID', '3')),
            ('platEncID bool最良', lambda f: setattr(
                f['cmap'].tables[1], 'platEncID', True))):
        expect_all_th070(label, mutate, 'constructed', 'が不正で')

    def mac_only(platform='x'):
        def mutate(font):
            sub = CmapSubtable.newSubtable(0)
            sub.platformID, sub.platEncID, sub.language = \
                platform, 0, 0
            sub.cmap = {0x48: 'H'}
            font['cmap'].tables = [sub]
        return mutate
    expect_all_th070('MacのみplatformID文字列', mac_only(),
                     'constructed', 'platformID')

    # --- 対象コードの参照先不正は TH070 (是正前は H->None
    # が黙ってフォールバック/TH071、他は未捕捉 ValueError
    # または glyf 欠落文面) ---
    def set_best(code, value):
        def mutate(font):
            decompile_all(font)
            font['cmap'].tables[1].cmap[code] = value
        return mutate
    for label, value in (('None', None), ('int', 2),
                         ('bool', True)):
        expect_all_th070(f'H->{label}', set_best(0x48, value),
                         'constructed', 'cmap の参照先グリフ名')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_best(0x48, 'ZZZ'))
        expect_code('H->ZZZ -> cap TH070 (glyf辞書欠落)',
                    lambda: gen.cap_height_ref(font),
                    mp.TH070, "glyf にグリフ 'ZZZ' がなく")
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_best(0x48, 'ZZZ'))
        expect_code('H->ZZZ -> resolveU TH070',
                    lambda: mp.resolve_glyph(font, unicode_cp=0x48),
                    mp.TH070, 'cmap の参照先グリフ名')
    # 対象外コードの参照先不正は cap・対象コード解決では
    # 既存受理を維持し、そのコード指定だけ TH070。
    # _name_to_cp は逆引きで一致が読めれば受理し、一致が
    # 無く非文字列の参照先があると不在を証明できず TH070。
    for label, value in (('ZZZ', 'ZZZ'), ('None', None)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_best(0x41, value))
            check(f'A->{label} cap・resolveU48・name2cp(H)受理 '
                  '(既存境界)',
                  gen.cap_height_ref(font) == 1400
                  and mp.resolve_glyph(font, unicode_cp=0x48) == 1
                  and srcmod._name_to_cp(font, 'H') == 0x48)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_best(0x41, value))
            expect_code(f'A->{label} -> resolveU41 TH070',
                        lambda: mp.resolve_glyph(
                            font, unicode_cp=0x41),
                        mp.TH070, 'cmap の参照先グリフ名')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_best(0x41, None))
        expect_code('A->None name2cp(不在名) -> TH070',
                    lambda: srcmod._name_to_cp(font, 'foo'),
                    mp.TH070, 'cmap の参照先グリフ名')

    # --- Unicode cmap 不在・未収録は既存境界を維持
    # (cap フォールバック・resolve TH071・name2cp 単文字) ---
    def clear_best(font):
        decompile_all(font)
        for sub in font['cmap'].tables:
            sub.cmap = {}
    for label, mutate in (
            ('空辞書', clear_best),
            ('tables=[]', lambda f: setattr(
                f['cmap'], 'tables', [])),
            ('Macのみ', mac_only(platform=1))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            check(f'{label} cap=head.yMaxフォールバック受理',
                  gen.cap_height_ref(font) == 1234)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_code(f'{label} resolveU -> TH071 (維持)',
                        lambda: mp.resolve_glyph(
                            font, unicode_cp=0x48),
                        mp.TH071, 'cmap にない')
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            check(f'{label} name2cp単文字受理 (維持)',
                  srcmod._name_to_cp(font, 'H') == 0x48)
    def fmt14_only(font):
        sub = CmapSubtable.newSubtable(14)
        sub.platformID, sub.platEncID, sub.language = 0, 5, 0xFF
        sub.cmap = {}
        sub.uvsDict = {0xFE00: [(0x41, 'A')]}
        font['cmap'].tables = [sub]
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, fmt14_only)
        check('形式14のみ capフォールバック受理 (維持)',
              gen.cap_height_ref(font) == 1234)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, fmt14_only)
        expect_code('形式14のみ resolveU -> TH071 (維持)',
                    lambda: mp.resolve_glyph(font, unicode_cp=0x48),
                    mp.TH071, 'Unicode cmap を持たず')
    # 最良サブテーブルに H が無ければ低優先にあっても
    # H 不在 (fontTools の選択意味論を維持)。
    def drop_best_h(font):
        decompile_all(font)
        font['cmap'].tables[1].cmap.pop(0x48)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop_best_h)
        check('最良にH無し capフォールバック受理 (維持)',
              gen.cap_height_ref(font) == 1234)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_best(0x48, 'A'))
        check('最良H->A cap=700・resolveU=2受理 (維持)',
              gen.cap_height_ref(font) == 700
              and mp.resolve_glyph(font, unicode_cp=0x48) == 2)

    # --- 選択されないサブテーブル・無関係な欄の破損は
    # 既存受理を維持 (結果決定に不要) ---
    def add_mac_none(font):
        sub = CmapSubtable.newSubtable(0)
        sub.platformID, sub.platEncID, sub.language = 1, 0, 0
        sub.cmap = None
        font['cmap'].tables.append(sub)

    def add_fmt14_bad(font):
        sub = CmapSubtable.newSubtable(14)
        sub.platformID, sub.platEncID, sub.language = 0, 5, 0xFF
        sub.cmap = {}
        sub.uvsDict = {0xFE00: [(0x41, 'ZZZ')]}
        font['cmap'].tables.append(sub)
    accept_mutations = (
        ('低優先cmap=None', lambda f: setattr(
            f['cmap'].tables[0], 'cmap', None)),
        ('低優先cmap=str', lambda f: setattr(
            f['cmap'].tables[0], 'cmap', 'x')),
        ('低優先cmap削除 (展開後)', lambda f: (
            decompile_all(f),
            delattr(f['cmap'].tables[0], 'cmap'))),
        ('低優先未展開data切断', lambda f: setattr(
            f['cmap'].tables[0], 'data', b'\x00')),
        ('Mac追加cmap=None', add_mac_none),
        ('形式14追加uvs欠落名', add_fmt14_bad),
        ('形式99全', lambda f: [
            setattr(s, 'format', 99) for s in f['cmap'].tables]),
        ('tableVersion文字列', lambda f: setattr(
            f['cmap'], 'tableVersion', 'x')),
        ('cmap.data併存', lambda f: setattr(
            f['cmap'], 'data', b'junk')),
        ('tables=tuple', lambda f: setattr(
            f['cmap'], 'tables', tuple(f['cmap'].tables))),
        ('文字列キー追加', lambda f: (
            decompile_all(f),
            [s.cmap.__setitem__('X', 'H')
             for s in f['cmap'].tables])),
    )
    for label, mutate in accept_mutations:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            check(f'{label} cap・resolveU・name2cp受理 (既存境界)',
                  gen.cap_height_ref(font) == 1400
                  and mp.resolve_glyph(font, unicode_cp=0x48) == 1
                  and srcmod._name_to_cp(font, 'H') == 0x48)

    # --- cmap を要求しない入口は既存受理を維持 ---
    for label, mutate in (
            ('tables=None', lambda f: setattr(
                f['cmap'], 'tables', None)),
            ('cmap実体None', lambda f: f.tables.__setitem__(
                'cmap', None)),
            ('cmap欠落', lambda f: f.__delitem__('cmap'))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            check(f'{label} gid/name・extract・point_count受理 '
                  '(既存境界)',
                  mp.resolve_glyph(font, gid=1) == 1
                  and mp.resolve_glyph(font, name='H') == 1
                  and gen.extract_outline(font, 1)[0] == RECT_H
                  and mp.glyph_point_count(font, 1) == 4
                  and srcmod._resolve_gid(font, 'H') == 1)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables', None))
        expect_code('tables=None _resolve_gid順外名 -> TH070',
                    lambda: srcmod._resolve_gid(font, 'X'),
                    mp.TH070, 'cmap.tables が列でなく')

    # --- DefaultTable 生 cmap (全入口が受理する構築形) ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        raw = font['cmap'].compile(font)

    def set_default(data):
        def mutate(font):
            table = DefaultTable('cmap')
            table.data = data
            font['cmap'] = table
        return mutate
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_default(raw))
        check('DefaultTable生cmap正常 cap・resolveU・name2cp受理',
              gen.cap_height_ref(font) == 1400
              and mp.resolve_glyph(font, unicode_cp=0x48) == 1
              and srcmod._name_to_cp(font, 'H') == 0x48)
    for label, data in (('切断', raw[:10]), ('空', b''),
                        ('dataNone', None)):
        expect_all_th070(f'DefaultTable生cmap{label}',
                         set_default(data), 'constructed', 'cmap')

    # --- lazy 生 cmap の記録破損は TH070 (是正前は未捕捉
    # struct.error)。版数欄は選択に不要で既存受理。 ---
    def patched_path(td, patch):
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        probe = TTFont(base, lazy=True)
        entry = probe.reader.tables['cmap']
        offset = entry.offset
        probe.close()
        data = bytearray(Path(base).read_bytes())
        patch(data, offset)
        path = str(Path(td) / 'patched.ttf')
        Path(path).write_bytes(bytes(data))
        return path
    for label, patch in (
            ('記録数99', lambda d, o: d.__setitem__(
                slice(o + 2, o + 4), struct.pack('>H', 99))),
            ('記録offset範囲外', lambda d, o: d.__setitem__(
                slice(o + 8, o + 12), struct.pack('>I', 9999)))):
        with tempfile.TemporaryDirectory() as td:
            path = patched_path(td, patch)
            font = TTFont(path, lazy=True, recalcBBoxes=False)
            expect_code(f'lazy生cmap{label} cap -> TH070',
                        lambda: gen.cap_height_ref(font),
                        mp.TH070, 'cmap テーブルが読めず')
        with tempfile.TemporaryDirectory() as td:
            path = patched_path(td, patch)
            font = TTFont(path, lazy=True, recalcBBoxes=False)
            expect_code(f'lazy生cmap{label} resolveU -> TH070',
                        lambda: mp.resolve_glyph(
                            font, unicode_cp=0x48),
                        mp.TH070, 'cmap テーブルが読めず')
    with tempfile.TemporaryDirectory() as td:
        path = patched_path(
            td, lambda d, o: d.__setitem__(
                slice(o, o + 2), struct.pack('>H', 99)))
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        check('lazy生cmap版数99 cap・resolveU受理 (既存境界)',
              gen.cap_height_ref(font) == 1400
              and mp.resolve_glyph(font, unicode_cp=0x48) == 1)

    # --- WOFF 読込形も同一境界 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        woff_font = TTFont(base, recalcBBoxes=False)
        woff_font.flavor = 'woff'
        woff = str(Path(td) / 'base.woff')
        woff_font.save(woff)
        for lazy in (False, True):
            label = 'lazy' if lazy else '実体化済み'
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            check(f'WOFF {label} 正常 cap・resolveU受理 (既存境界)',
                  gen.cap_height_ref(font) == 1400
                  and mp.resolve_glyph(font, unicode_cp=0x48) == 1)
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            font['cmap'].tables = None
            expect_code(f'WOFF {label} tables=None cap -> TH070',
                        lambda font=font: gen.cap_height_ref(font),
                        mp.TH070, 'cmap.tables が列でなく')
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            font.tables['cmap'] = None
            expect_code(
                f'WOFF {label} cmap実体None resolveU -> TH070',
                lambda font=font: mp.resolve_glyph(
                    font, unicode_cp=0x48),
                mp.TH070, '実体が None')
            check(f'WOFF {label} cmap実体None 拒否で復活なし',
                  font.tables.get('cmap') is None)
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            del font['cmap']
            expect_code(f'WOFF {label} cmap欠落 resolveU -> TH070',
                        lambda font=font: mp.resolve_glyph(
                            font, unicode_cp=0x48),
                        mp.TH070, '必須テーブル cmap がない')

    # --- unicode_cp の形・診断優先順 ---
    for cp in ('H', 72.0, True, -1, 0x110000):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(f'unicode_cp={cp!r} -> TH071',
                        lambda font=font, cp=cp: mp.resolve_glyph(
                            font, unicode_cp=cp),
                        mp.TH071, 'unicode_cp=')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables', None))
        expect_code('gid範囲外+unicode+tables=None -> TH071が先',
                    lambda: mp.resolve_glyph(
                        font, gid=99, unicode_cp=0x48),
                    mp.TH071, 'gid=99')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables', None))
        expect_code('名前欠落+tables=None -> TH071が先',
                    lambda: mp.resolve_glyph(
                        font, name='ZZZ', unicode_cp=0x48),
                    mp.TH071, "グリフ名 'ZZZ' がない")
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables', None))
        expect_code('unicode_cp不正+tables=None -> TH071が先',
                    lambda: mp.resolve_glyph(
                        font, unicode_cp='H'),
                    mp.TH071, 'unicode_cp=')
    # _name_to_cp 一致項目のキー不正は TH070、非一致の
    # 不正キーは既存受理。
    def bad_match_key(font):
        decompile_all(font)
        for sub in font['cmap'].tables:
            sub.cmap = {'X': 'H', 0x41: 'A'}
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_match_key)
        expect_code('name2cp一致キー文字列 -> TH070',
                    lambda: srcmod._name_to_cp(font, 'H'),
                    mp.TH070, 'cmap のキー')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_match_key)
        check('name2cp非一致不正キーあり A受理 (既存境界)',
              srcmod._name_to_cp(font, 'A') == 0x41)

    # --- 全入口は従来どおり TH070 (program_from_source) ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, lambda f: setattr(f['cmap'], 'tables', None))
        expect_code('tables=None program_from_source -> TH070',
                    lambda: srcmod.program_from_source(
                        font, GLYPH_SRC, mp.ModifyConfig()),
                    mp.TH070, 'cmap')

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} cap・resolveU (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap() or {}
        order = font.getGlyphOrder()
        gid = order.index(best[0x48])
        check(f'{label} cap・resolveU (H) 受理',
              gen.cap_height_ref(font) > 0
              and mp.resolve_glyph(font, unicode_cp=0x48) == gid,
              f"(numGlyphs={len(order)})")
    # glyf を持たないカラー絵文字は H 不在フォールバック
    # 受理・unicode 指定 TH071 の既存境界を維持する。
    if Path(NOTO_EMOJI).is_file():
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        check('NotoColorEmoji capフォールバック受理 (既存境界)',
              gen.cap_height_ref(font) > 0)
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        expect_code('NotoColorEmoji resolveU -> TH071 (維持)',
                    lambda: mp.resolve_glyph(font, unicode_cp=0x48),
                    mp.TH071, 'cmap にない')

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
