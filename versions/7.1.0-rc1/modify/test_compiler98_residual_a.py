#!/usr/bin/env python3
"""compiler98 系統A: name テーブルの構造不正の是正。

残FAIL「name/OS/2 等の他保持テーブル内容の構造不正」の
うち name を是正した (OS/2 は残FAILとして維持)。
実測 (是正前) 生 name の空・ヘッダ切断・format 2・
count 宣言過大・文字列範囲がテーブル長を超える形・
format 1 の langTag 列切断/範囲超過は open_input を
受理し modify_file でバイト保持されたまま出力され、
再読込では未捕捉 struct.error となるか該当レコードが
黙って落ちた。実体化済み形でも names の None・文字列・
辞書・tuple、レコードの None・辞書、platformID /
platEncID / langID / nameID の uint16 範囲外・bool /
float / 文字列・欠落、string の None・int (ゼロ列へ
化ける)・欠落・符号化で表せない文字列・65,535B 超過、
レコード件数による stringOffset 超過、重複除去後の
文字列 offset 超過、format 1 等の名乗り (保存時に
format 0 へ黙って正規化) は plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口を受理し、保存時に未捕捉例外か黙った正規化と
なった。

是正は _check_name_table を新設し、全入口で gasp 判定の
後に既存コード TH070 (新規診断なし) で部分変更前に
止めることである。未実体化の lazy 入力は name を
実体化せず生バイト列だけを見るため、正常な format 1
(langTag 含む) はバイト保持のまま受理する。重複
レコード・並び順逆・stringOffset の隙間/重なり・末尾
バイト・レコード0件・実体化形の names 欠落 (空
テーブル)・format 0 明示・符号化で表せる文字列としての
string、extract_outline / cap_height_ref の対象限定
受理は維持する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜97 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables._n_a_m_e import NameRecord  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]
UTF16_TEST = b'\x00T\x00e\x00s\x00t'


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
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except gen.GenerateError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def rec(**kwargs):
    record = NameRecord()
    record.platformID = 3
    record.platEncID = 1
    record.langID = 0x409
    record.nameID = 1
    record.string = UTF16_TEST
    for key, value in kwargs.items():
        setattr(record, key, value)
    return record


def set_names(names):
    def mutate(font):
        font['name'].names = names
    return mutate


def make_font(td, mutate, constructed=True):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if constructed:
        font.reader = None
    mutate(font)
    return font


def name_raw(records, fmt=0, count=None, soff=None,
             strings=b'Test' + UTF16_TEST, langtags=None,
             trailing=b''):
    body = b''.join(struct.pack('>HHHHHH', *r) for r in records)
    extra = b''
    if fmt == 1:
        tags = langtags or []
        extra = struct.pack('>H', len(tags)) + b''.join(
            struct.pack('>HH', *tag) for tag in tags)
    if soff is None:
        soff = 6 + len(body) + len(extra)
    if count is None:
        count = len(records)
    return (struct.pack('>HHH', fmt, count, soff) + body + extra
            + strings + trailing)


GOOD_RECORD = (3, 1, 0x409, 1, 8, 4)
FORMAT1_RAW = name_raw(
    [(3, 1, 0x409, 1, 8, 5)], fmt=1, langtags=[(5, 0)],
    strings=b'en-US' + UTF16_TEST)


def build_raw_font(td, raw):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    table = DefaultTable('name')
    table.data = raw
    font['name'] = table
    path = str(Path(td) / 'name.ttf')
    font.save(path)
    return path


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td, lambda f: None),
                            mp.ModifyConfig(), mp.Payload())
    direct_entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
    )

    # --- 実体化済み name の構造不正は直接全入口で TH070 ---
    def field_missing(font):
        record = rec()
        del record.platEncID
        font['name'].names = [record]

    def string_missing(font):
        record = rec()
        del record.string
        font['name'].names = [record]

    def names_missing(font):
        if hasattr(font['name'], 'names'):
            del font['name'].names

    def default_no_data(font):
        font['name'] = DefaultTable('name')

    def default_data_str(font):
        table = DefaultTable('name')
        table.data = 'xxxx'
        font['name'] = table

    def default_data_raw_bad(font):
        table = DefaultTable('name')
        table.data = name_raw([(3, 1, 0x409, 1, 99, 4)])
        font['name'] = table

    def format_attr(value):
        def mutate(font):
            font['name'].names = [rec()]
            font['name'].format = value
        return mutate

    bad_forms = (
        ('names None', set_names(None), ('name', 'names')),
        ('names tuple', set_names((rec(),)), ('name', 'names')),
        ('レコード None', set_names([None]),
         ('name', 'platformID')),
        ('platformID 70000',
         set_names([rec(platformID=70000)]),
         ('name', 'platformID=70000')),
        ('platformID -1', set_names([rec(platformID=-1)]),
         ('name', 'platformID=-1')),
        ('platformID bool', set_names([rec(platformID=True)]),
         ('name', 'platformID=True')),
        ('platformID float', set_names([rec(platformID=3.0)]),
         ('name', 'platformID=3.0')),
        ('platEncID 70000',
         set_names([rec(platEncID=70000)]),
         ('name', 'platEncID=70000')),
        ('langID 文字列', set_names([rec(langID='en')]),
         ('name', 'langID')),
        ('nameID 70000', set_names([rec(nameID=70000)]),
         ('name', 'nameID=70000')),
        ('platEncID 欠落', field_missing,
         ('name', 'platEncID')),
        ('string None', set_names([rec(string=None)]),
         ('name', 'string=None')),
        ('string int', set_names([rec(string=123)]),
         ('name', 'string=123')),
        ('string 欠落', string_missing, ('name', 'string')),
        ('string 符号化不可',
         set_names([rec(platformID=1, platEncID=0, langID=0,
                        string='あ')]),
         ('name', '符号化で表せない')),
        ('文字列長 65536B',
         set_names([rec(string=b'x' * 65536)]),
         ('name', '文字列長 65536B')),
        ('レコード 5461件',
         set_names([rec(nameID=i, string=b'x')
                    for i in range(5461)]),
         ('name', 'stringOffset 65538')),
        ('文字列 offset 累積超過',
         set_names([rec(nameID=i,
                        string=bytes([i + 1]) * 30000)
                    for i in range(4)]),
         ('name', 'offset 90000')),
        ('format 属性 1', format_attr(1),
         ('name', 'format=1')),
        ('format 属性 文字列', format_attr('0'),
         ('name', 'format')),
        ('テーブル None',
         lambda f: f.__setitem__('name', None),
         ('name', 'None')),
        ('DefaultTable data 無し', default_no_data,
         ('name', 'data')),
        ('DefaultTable data 文字列', default_data_str,
         ('name', 'data')),
        ('DefaultTable 生文字列範囲超過', default_data_raw_bad,
         ('name', '文字列範囲')),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'name 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)
    # apply_modify は部分変更前に止まり集合・順・名前を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_names([rec(platformID=70000)]))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        before_names = list(font['name'].names)
        expect_th070('name platformID 70000 -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'name', 'platformID=70000')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'name レコード不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['name'].names == before_names)
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_names([rec(platformID=70000)]),
            constructed=False)
        expect_th070('name platformID 70000 reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'name', 'platformID=70000')
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[3], bad_forms[0],
                                       bad_forms[14]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'name 不正 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    *needles)

    # --- 生 name の構造不正はファイル入口で TH070 ---
    raw_bad = (
        ('空テーブル', b'', ('ヘッダに満たない',)),
        ('ヘッダ切断', b'\x00\x00\x00\x01\x00',
         ('ヘッダに満たない',)),
        ('format 2', name_raw([GOOD_RECORD], fmt=2),
         ('format 2',)),
        ('count 宣言過大',
         name_raw([GOOD_RECORD], count=100), ('count 100件',)),
        ('文字列範囲超過',
         name_raw([(3, 1, 0x409, 1, 99, 4)]), ('文字列範囲',)),
        ('文字列 offset 範囲外 (長さ0)',
         name_raw([(3, 1, 0x409, 1, 0, 999)]), ('文字列範囲',)),
        ('stringOffset 範囲外',
         name_raw([GOOD_RECORD], soff=999), ('文字列範囲',)),
        ('format 1 langTag 範囲超過',
         name_raw([(3, 1, 0x409, 1, 8, 5)], fmt=1,
                  langtags=[(99, 0)],
                  strings=b'en-US' + UTF16_TEST),
         ('langTag0',)),
        ('format 1 langTagCount 切断',
         struct.pack('>HHH', 1, 0, 6), ('langTagCount',)),
        ('format 1 langTag 列切断',
         struct.pack('>HHH', 1, 0, 12)
         + struct.pack('>H', 2) + struct.pack('>HH', 5, 0),
         ('langTagCount 2件',)),
    )
    for label, raw, needles in raw_bad:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            expect_th070(f'生 name 不正 {label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         'name', *needles)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(
            td, name_raw([(3, 1, 0x409, 1, 99, 4)]))
        out = str(Path(td) / 'out.ttf')
        expect_th070('生 name 文字列範囲超過 -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'name', '文字列範囲')
        check('modify_file 拒否で出力ファイルなし',
              not Path(out).exists())

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def no_name(font):
        del font['name']

    normal_forms = (
        ('name 無し', no_name),
        ('通常レコード', set_names([rec()])),
        ('names 欠落 (空)', names_missing),
        ('names 空リスト', set_names([])),
        ('重複レコード', set_names([rec(), rec()])),
        ('並び順逆',
         set_names([rec(nameID=2),
                    rec(platformID=1, platEncID=0, langID=0,
                        string=b'Test')])),
        ('string 文字列', set_names([rec(string='Test')])),
        ('string bytearray',
         set_names([rec(string=bytearray(UTF16_TEST))])),
        ('format 0 明示', format_attr(0)),
        ('累積文字列 3件 (末尾超過のみ)',
         set_names([rec(nameID=i,
                        string=bytes([i + 1]) * 30000)
                    for i in range(3)])),
    )
    for label, mutate in normal_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)

    # --- 生 name の正常形はファイル入口で受理・保持 ---
    raw_normal = (
        ('format 0 通常', name_raw([GOOD_RECORD])),
        ('format 1 langTag 付き', FORMAT1_RAW),
        ('重複レコード',
         name_raw([GOOD_RECORD, GOOD_RECORD])),
        ('並び順逆',
         name_raw([(3, 1, 0x409, 2, 8, 4), (1, 0, 0, 1, 4, 0)])),
        ('末尾バイト',
         name_raw([GOOD_RECORD], trailing=b'XYZ')),
        ('stringOffset 隙間',
         name_raw([GOOD_RECORD], soff=22,
                  strings=b'XXXXTest' + UTF16_TEST)),
        ('stringOffset 重なり',
         name_raw([(3, 1, 0x409, 1, 4, 0)], soff=6,
                  strings=b'')),
        ('レコード0件', name_raw([], strings=b'')),
        ('レコード0件 stringOffset 範囲外',
         struct.pack('>HHH', 0, 0, 999)),
    )
    for label, raw in raw_normal:
        with tempfile.TemporaryDirectory() as td:
            path = build_raw_font(td, raw)
            font = mp.open_input(path)
            check(f'生 name 正常形 {label} -> open_input 受理・'
                  'name 未実体化',
                  'name' not in font.tables)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, name_raw([GOOD_RECORD]))
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('生 name 正常形 -> modify_file でバイト保持',
              mp.table_bytes(out, 'name')
              == name_raw([GOOD_RECORD]))
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, FORMAT1_RAW)
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('生 name format 1 -> modify_file で langTag 含め'
              'バイト保持',
              mp.table_bytes(out, 'name') == FORMAT1_RAW)
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(
            td, name_raw([GOOD_RECORD, GOOD_RECORD]))
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        font = TTFont(out, recalcBBoxes=False)
        check('生 name 重複レコード -> modify_file で2件保持',
              len(font['name'].names) == 2)
    # lazy 入力は本判定で name を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        path = build_raw_font(td, name_raw([GOOD_RECORD]))
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_name_table(font)
        check('lazy 未実体化 -> 本判定受理・name 未実体化のまま',
              'name' not in font.tables)

    # stub 形: 不正レコードは TH070、正常は受理、辞書形も判定。
    def stub_record(**kwargs):
        fields = dict(platformID=3, platEncID=1, langID=0x409,
                      nameID=1, string=UTF16_TEST)
        fields.update(kwargs)
        return SimpleNamespace(**fields)

    def stub(names):
        return SimpleNamespace(
            tables={'name': SimpleNamespace(names=names)})
    expect_th070('stub platformID 70000 -> 本判定 TH070',
                 lambda: mp._check_name_table(
                     stub([stub_record(platformID=70000)])),
                 'name', 'platformID=70000')
    check('stub 正常レコード -> 本判定受理',
          mp._check_name_table(stub([stub_record()])) is None)
    check('stub string 文字列 (toBytes 無し) -> 本判定受理',
          mp._check_name_table(
              stub([stub_record(string='Test')])) is None)
    expect_th070('stub 辞書形 names None -> 本判定 TH070',
                 lambda: mp._check_name_table(
                     {'name': SimpleNamespace(names=None)}),
                 'name', 'names')
    check('stub name 無し -> 本判定受理',
          mp._check_name_table(SimpleNamespace(tables={})) is None)
    # 境界: レコード 5460件・文字列長 65535B は受理する。
    check('stub レコード 5460件 -> 本判定受理',
          mp._check_name_table(stub(
              [stub_record(nameID=i, string=b'x')
               for i in range(5460)])) is None)
    check('stub 文字列長 65535B -> 本判定受理',
          mp._check_name_table(stub(
              [stub_record(string=b'x' * 65535)])) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_names([rec(platformID=70000)]))
        check('name 不正 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('name 不正 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 既存構造診断が本判定より先に立つ (metrics 余分項目)。
    def metrics_and_name_bad(font):
        font['hmtx'].metrics['EXTRA'] = (500, 0)
        font['name'].names = [rec(platformID=70000)]
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, metrics_and_name_bad)
        expect_th070('metrics 余分項目 + name 不正 -> make_plan は'
                     'metrics 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'hmtx.metrics', "'EXTRA'")

    # --- 実フォント (誤拒否なし。name 持ち含む) ---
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
        has_name = 'name' in font
        mp._check_name_table(font)
        check(f'{label} name 本判定・plan_bases 受理',
              'name' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(name={has_name}, "
              f"numGlyphs={font['maxp'].numGlyphs})")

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


if __name__ == "__main__":
    raise SystemExit(main())
