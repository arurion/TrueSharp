#!/usr/bin/env python3
"""compiler77 系統A: 残FAIL縮小。

post ヘッダ他欄8欄 (formatType 以外: italicAngle・
underlinePosition・underlineThickness・isFixedPitch・
minMemType42・maxMemType42・minMemType1・maxMemType1) の
形・範囲。compiler72 は formatType の形・値と生 post
32B未満、compiler76 は形式別内容を閉じたが、ヘッダ他欄は
残FAILだった。実測 (是正前): 直接 TTFont で各欄を型範囲外・
True・float (italicAngle は int)・文字列・None・属性欠落に
すると make_plan・plan_bases・generate_payload・
program_from_source を素通りし、apply_modify の後保存時に
未捕捉 TypeError/ValueError/OverflowError/KeyError/
struct.error となった (形式1.0・3.0・4.0 でもヘッダは
常時再コンパイルされるため同形)。True/False は整数欄で
1/0、italicAngle では 1.0/0.0 として、italicAngle の int
は float として、Fixed で表せない float (0.1 等) は量子化
(0.100006…) で値が変わって、それぞれ黙って正規化された。

是正は、italicAngle が Fixed 16.16 で正確に表せる float、
underlinePosition・underlineThickness が int16、
isFixedPitch と min/maxMem 4欄が uint32 の整数 (bool は
数えない) であることを TH070 で止めることである。型範囲内
の宣言値 (isFixedPitch の2以上、min/maxMem の0や
min>max、underlineThickness の0・負値、italicAngle の
正値・極端な角度等の設計値) は往復で正確に保持される
既存受理として維持し、生バイト列の欄も型範囲内として
受理する。判定は open_input・make_plan・apply_modify・
plan_bases (generate_payload 経由)・program_from_source
の全入口で glyphOrder 導出より前に行い、make_plan 後
破壊・make_plan 迂回でも部分変更前に止める。lazy 入力は
生ヘッダ先頭だけを見て post・hmtx を実体化しない。正常
入力の生成バイトは不変である (システムの glyf フォント
1,844件は italicAngle -16.333…〜0.0・underlinePosition
-393〜-2・underlineThickness 20〜215・isFixedPitch
0/1・min/maxMem 4欄は全件0)。

残FAIL: post.glyphOrder 一時属性・font.glyphOrder=None・
空名/重複グリフ順の実態、実体化済み post での numGlyphs
欄不整合 (欄を保持しないため証明不能)、loca の値自体、
cmap の参照先欠落、必須テーブル内容の構造不正全般の残り、
後方ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
非単点 FDEF ID、CVT 規範の本文明記、注釈なし素通り
(意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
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
HEADER_FIELDS = ('italicAngle', 'underlinePosition',
                 'underlineThickness', 'isFixedPitch',
                 'minMemType42', 'maxMemType42',
                 'minMemType1', 'maxMemType1')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT), ('A', 0x41, RECT)],
                  [1000, 1000], lsbs=[100, 100])


def direct_font(td):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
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


def patch_table(data: bytes, tag: str, new_len=None,
                writes=()) -> bytes:
    """テーブルのディレクトリ長 / 欄値を差し替え、
    チェックサムを整合させる。"""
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
        if new_len is not None:
            length = new_len
            data[entry + 12:entry + 16] = struct.pack('>I', length)
        checksum = mp._table_checksum(bytes(data), tag,
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError(f'{tag} テーブルがない')


def expect_bad_field(field, label, value):
    """直接 TTFont の欄不正 -> make_plan TH070、値・
    テーブル集合・グリフ順は不変。"""
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        setattr(font['post'], field, value)
        before = set(font.keys())
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            check(f'post.{field} {label} -> make_plan TH070',
                  False, '(受理された)')
        except mp.ModifyError as e:
            kept = font['post'].__dict__[field]
            check(f'post.{field} {label} -> make_plan TH070',
                  e.code == mp.TH070
                  and f'post.{field}' in e.message
                  and (kept is value or kept == value)
                  and set(font.keys()) == before
                  and font.getGlyphOrder()
                  == ['.notdef', 'H', 'A'],
                  f"({e.code}: {e.message})")
        except Exception as e:
            check(f'post.{field} {label} -> make_plan TH070',
                  False, f'(未捕捉 {type(e).__name__}: {e})')


def main() -> int:
    # --- 直接 TTFont: italicAngle (Fixed 16.16) の形不正 ---
    # 是正前は保存時に未捕捉例外・黙った正規化・量子化だった。
    for label, value in (
            ('int 0', 0), ('int 1', 1), ('True', True),
            ('False', False), ('文字列', 'x'), ('None', None),
            ('Fixedで表せない0.1', 0.1),
            ('範囲外32768.0', 32768.0),
            ('範囲外-32768-1/65536', -32768.0 - 1 / 65536),
            ('NaN', float('nan')), ('inf', float('inf')),
            ('-inf', float('-inf'))):
        expect_bad_field('italicAngle', label, value)

    # --- 直接 TTFont: underline 2欄 (int16) の形不正 ---
    for field in ('underlinePosition', 'underlineThickness'):
        for label, value in (
                ('True', True), ('float', 100.0),
                ('文字列', 'x'), ('None', None),
                ('範囲外32768', 32768), ('範囲外-32769', -32769)):
            expect_bad_field(field, label, value)

    # --- 直接 TTFont: isFixedPitch・min/maxMem 4欄
    #     (uint32) の形不正 ---
    for field in ('isFixedPitch', 'minMemType42',
                  'maxMemType42', 'minMemType1', 'maxMemType1'):
        for label, value in (
                ('True', True), ('float', 1.0),
                ('文字列', 'x'), ('None', None),
                ('負-1', -1), ('範囲外2^32', 2 ** 32)):
            expect_bad_field(field, label, value)
    expect_bad_field('isFixedPitch', 'False', False)

    # --- 直接 TTFont: 8欄の属性欠落 ---
    for field in HEADER_FIELDS:
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            delattr(font['post'], field)
            expect_th070(f'post.{field}属性欠落 '
                         '-> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(),
                             mp.Payload()),
                         f'post.{field}')

    # --- 形式1.0・3.0・4.0 でもヘッダは判定する ---
    for fmt in (1.0, 3.0, 4.0):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            font['post'].formatType = fmt
            if fmt == 1.0:
                # compiler90 追随: 形式1.0 の正常形は標準名列
                # であり、順が食い違う形はヘッダ検査より先に
                # TH070 になるため正常形へ寄せる。
                font.glyphOrder = ['.notdef', '.null',
                                   'nonmarkingreturn']
            font['post'].italicAngle = 'x'
            expect_th070(f'post形式{fmt} italicAngle文字列 '
                         '-> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(),
                             mp.Payload()),
                         'post.italicAngle')

    # --- 他入口でも TH070 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['post'].isFixedPitch = True
        expect_th070('post.isFixedPitch=True '
                     '-> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     'post.isFixedPitch')
        expect_th070('post.isFixedPitch=True '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     'post.isFixedPitch')
        expect_th070('post.isFixedPitch=True '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     'post.isFixedPitch')
    with tempfile.TemporaryDirectory() as td:
        # 生 post が固定ヘッダ長32B未満のファイル (compiler72
        # と同じ境界) は open_input で TH070。
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        bad = str(Path(td) / 'bad.ttf')
        Path(bad).write_bytes(patch_table(
            Path(base).read_bytes(), 'post', new_len=31))
        expect_th070('ファイル post長31B -> open_input TH070',
                     lambda: mp.open_input(bad), 'post')

    # --- make_plan 後破壊・make_plan 迂回でも部分変更前 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['post'].minMemType42 = -1
        before = set(font.keys())
        expect_th070('make_plan後 post.minMemType42=-1 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     'post.minMemType42')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font['post'].underlinePosition = 32768
        before = set(font.keys())
        expect_th070('make_plan迂回 post.underlinePosition=32768 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     'post.underlinePosition')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり (型範囲内の設計値・極端値) ---
    for label, values in (
            ('通常値', dict(italicAngle=-12.5,
                            underlinePosition=-150,
                            underlineThickness=100,
                            isFixedPitch=1, minMemType42=0,
                            maxMemType42=0, minMemType1=0,
                            maxMemType1=0)),
            ('極端値1', dict(italicAngle=-32768.0,
                             underlinePosition=32767,
                             underlineThickness=-1,
                             isFixedPitch=2, minMemType42=100,
                             maxMemType42=50,
                             minMemType1=2 ** 32 - 1,
                             maxMemType1=0)),
            ('極端値2',
             dict(italicAngle=32767.0 + 65535 / 65536,
                  underlinePosition=-32768,
                  underlineThickness=0,
                  isFixedPitch=2 ** 32 - 1, minMemType42=0,
                  maxMemType42=2 ** 32 - 1, minMemType1=1,
                  maxMemType1=1)),
            ('正のitalicAngle・最小刻み',
             dict(italicAngle=1 / 65536,
                  underlinePosition=0,
                  underlineThickness=32767,
                  isFixedPitch=0, minMemType42=0,
                  maxMemType42=0, minMemType1=0,
                  maxMemType1=0))):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            for field, value in values.items():
                setattr(font['post'], field, value)
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            mp.apply_modify(font, cfg, payload, plan)
            out = str(Path(td) / 'o.ttf')
            font.save(out)
            got = TTFont(out, recalcBBoxes=False)['post']
            check(f'postヘッダ{label} -> 受理・値保持',
                  all(getattr(got, f) == v
                      for f, v in values.items()),
                  f"({[getattr(got, f) for f in HEADER_FIELDS]})")
    with tempfile.TemporaryDirectory() as td:
        # 生バイト列の極端な設計値も受理・保持 (型範囲内)。
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        path = str(Path(td) / 'in.ttf')
        Path(path).write_bytes(patch_table(
            Path(base).read_bytes(), 'post',
            writes=[(4, '>i', int(-12.5 * 65536)),
                    (8, '>h', 32767), (10, '>h', -1),
                    (12, '>I', 2), (16, '>I', 100),
                    (20, '>I', 50), (24, '>I', 2 ** 32 - 1),
                    (28, '>I', 0)]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)['post']
        check('ファイル postヘッダ極端値 -> 受理・値保持',
              (got.italicAngle, got.underlinePosition,
               got.underlineThickness, got.isFixedPitch,
               got.minMemType42, got.maxMemType42,
               got.minMemType1, got.maxMemType1)
              == (-12.5, 32767, -1, 2, 100, 50, 2 ** 32 - 1, 0))
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        got = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> ヘッダ・グリフ名保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got['post'].italicAngle == 0.0
              and got['post'].underlinePosition == -150
              and got['post'].underlineThickness == 100)

    # --- stub 単体 ---
    normal = dict(italicAngle=0.0, underlinePosition=-150,
                  underlineThickness=100, isFixedPitch=0,
                  minMemType42=0, maxMemType42=0,
                  minMemType1=0, maxMemType1=0)
    check('stub 正常ヘッダ -> 受理',
          mp._check_post_header_fields(
              {'post': SimpleNamespace(**normal)}) is None)
    expect_th070('stub post欠落 -> TH070',
                 lambda: mp._check_post_header_fields({}),
                 'post')
    for field in ('italicAngle', 'maxMemType1'):
        stub = dict(normal)
        del stub[field]
        expect_th070(f'stub {field}欠落 -> TH070',
                     lambda s=stub: mp._check_post_header_fields(
                         {'post': SimpleNamespace(**s)}),
                     f'post.{field}')
    expect_th070('stub italicAngle int -> TH070',
                 lambda: mp._check_post_header_fields(
                     {'post': SimpleNamespace(
                         **{**normal, 'italicAngle': 0})}),
                 'post.italicAngle')
    expect_th070('stub isFixedPitch bool -> TH070',
                 lambda: mp._check_post_header_fields(
                     {'post': SimpleNamespace(
                         **{**normal, 'isFixedPitch': True})}),
                 'post.isFixedPitch')

    # --- lazy 実体化なし・実フォント ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_post_header_fields(font)
        check('lazy 検査で post・hmtx 実体化なし',
              font.tables.get('post') is None
              and font.tables.get('hmtx') is None)
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} postヘッダ検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_post_header_fields(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('hmtx') is None)
        num = font['maxp'].numGlyphs
        check(f'{label} postヘッダ正常・実体化なし',
              unmaterialized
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
