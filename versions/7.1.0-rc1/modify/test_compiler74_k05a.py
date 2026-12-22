#!/usr/bin/env python3
"""compiler74 系統A: 残FAIL縮小。

head 他欄 (compiler69〜71 検査済みの unitsPerEm・
magicNumber・glyphDataFormat・tableVersion 以外の全欄:
fontRevision・checkSumAdjustment・flags・created・
modified・xMin・yMin・xMax・yMax・macStyle・
lowestRecPPEM・fontDirectionHint・indexToLocFormat) の
形・範囲の不正と生 head 長の不正。実測 (是正前): 直接
TTFont で各欄を型範囲外・True・float・文字列・None・
属性欠落にすると make_plan・plan_bases・
generate_payload・program_from_source を素通りし、
apply_modify の bbox 修復段 (部分変更の後) や保存時に
未捕捉 TypeError/AttributeError/KeyError/struct.error
となった。indexToLocFormat の 0/1 以外は計画段で未捕捉
TTLibError、None・False は 0 として黙って出力された。
True は 1 として、bbox 欄の一部は compiler57 の実態
修復に紛れて、checkSumAdjustment・modified は再計算・
上書きで、created の uint32 超過は fontTools の上位
バイト切り捨てで、fontRevision の int・True・Fixed で
表せない float (1.1 等) は 1.0 化・量子化で黙って
正規化されていた。生 head 長が固定長54Bでない
ファイル (切断・55B・60B) も open_input を素通りし
未捕捉 struct.error/AssertionError となり、
fontDirectionHint の列挙値 -2..2 外は不正値のまま
出力されていた (安全側でない既存受理)。

是正は、13欄が型範囲 (fontRevision は Fixed 16.16 で
正確に表せる float、fontDirectionHint は -2..2、
indexToLocFormat は 0/1、created/modified は往復できる
uint32 範囲) の形でない場合と生 head が54Bでない形
(末尾ゼロ2バイトの56B形は fontTools の許容どおり
維持) を TH070 で止めることである。上書き・実態修復で
結果が定まる欄でも形の取り違えは compiler68〜73 と
同じ境界で止める。一方、型範囲内の宣言値は従来どおり
受理し、bbox 実態修復 (compiler57)、flags・macStyle の
予約ビット、lowestRecPPEM=0、fontRevision の負値等の
設計値、生 created=0・uint32 超過の fontTools 展開時
正規化は壊さない。判定は open_input・make_plan・
apply_modify・plan_bases (generate_payload 経由)・
program_from_source の全入口で、head を実体化する
unitsPerEm 等の検査より前に行い、make_plan 後に
壊された形や make_plan を経ない直接 apply_modify でも
部分変更前に止める。未実体化の lazy 入力は生バイト列
だけを見て head・hmtx を実体化しない。正常入力の
生成バイトは不変である (システムの glyf フォント
1,844件は全件 head 長54B・fontDirectionHint=2・
indexToLocFormat 0/1・他欄は型範囲内、created=0 が
7件)。

残FAIL: numGlyphs とグリフ実態の不整合、indexToLocFormat
と loca 実態の不整合、グリフ順が読めない形での metrics
欠落・値不正、必須テーブルが存在するが内容が構造不正な
形の全般検証 (個別是正済みの範囲を除く。post の形式別
内容の切断等)、後方ジャンプ越し保持状態、上界証明不能な
動的添字/点番号、非単点 FDEF ID、CVT 規範の本文明記、
注釈なし素通り (意図的維持)、UNINTEGRATED 3件。失敗は
FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import math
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
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
INT_FIELDS = mp._HEAD_INT_FIELDS
ALL_FIELDS = ('fontRevision',) + tuple(f for f, _lo, _hi
                                       in INT_FIELDS)


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])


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


def patch_head(data: bytes, new_len=None, writes=()) -> bytes:
    """head のディレクトリ長 / 欄値 (head 先頭からの
    オフセット・書式・値) を差し替え、チェックサムを
    整合させる。"""
    data = bytearray(data)
    num_tables = struct.unpack('>H', data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4] != b'head':
            continue
        offset, length = struct.unpack(
            '>II', data[entry + 8:entry + 16])
        for off, fmt, value in writes:
            struct.pack_into(fmt, data, offset + off, value)
        if new_len is not None:
            length = new_len
            data[entry + 12:entry + 16] = struct.pack('>I', length)
        checksum = mp._table_checksum(bytes(data), 'head',
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError('head テーブルがない')


def main() -> int:
    # --- 整数12欄 × 不正6形: make_plan 冒頭で TH070、値・
    #     テーブル集合不変 ---
    # 是正前は素通りして適用段・保存時に未捕捉例外、または
    # 実態修復・上書きに紛れて黙って正規化された。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for field, lo, hi in INT_FIELDS:
            for value in (lo - 1, hi + 1, True, 1.5, '3', None):
                font = TTFont(base, recalcBBoxes=False)
                setattr(font['head'], field, value)
                before = set(font.keys())
                try:
                    mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload())
                    check(f'head.{field}={value!r} '
                          '-> make_plan TH070', False,
                          '(受理された)')
                except mp.ModifyError as e:
                    check(f'head.{field}={value!r} '
                          '-> make_plan TH070・不変',
                          e.code == mp.TH070
                          and f'head.{field}' in e.message
                          and getattr(font['head'], field) == value
                          and set(font.keys()) == before,
                          f"({e.code}: {e.message})")
                except Exception as e:
                    check(f'head.{field}={value!r} '
                          '-> make_plan TH070', False,
                          f'(未捕捉 {type(e).__name__}: {e})')
        # --- fontRevision の不正形 ---
        for value in (32768.0, -32768.5, 1, True, 1.1,
                      math.nan, math.inf, 'x', None):
            font = TTFont(base, recalcBBoxes=False)
            font['head'].fontRevision = value
            expect_th070(f'head.fontRevision={value!r} '
                         '-> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'head.fontRevision')
        # --- 属性欠落 (13欄) ---
        for field in ALL_FIELDS:
            font = TTFont(base, recalcBBoxes=False)
            delattr(font['head'], field)
            expect_th070(f'head.{field}属性欠落 '
                         '-> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         f'head.{field}')

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for field, value in (('flags', '3'),
                         ('indexToLocFormat', 2),
                         ('created', 2 ** 32)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['head'], field, value)
            expect_th070(f'head.{field}={value!r} '
                         '-> plan_bases TH070',
                         lambda: mp.plan_bases(
                             font, mp.ModifyConfig(), False),
                         f'head.{field}')
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['head'], field, value)
            expect_th070(f'head.{field}={value!r} '
                         '-> generate_payload TH070',
                         lambda: gen.generate_payload(
                             font, mp.ModifyConfig(), gen.Program()),
                         f'head.{field}')
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['head'], field, value)
            expect_th070(f'head.{field}={value!r} '
                         '-> program_from_source TH070',
                         lambda: srcmod.program_from_source(
                             font, GLYPH_SRC, mp.ModifyConfig()),
                         f'head.{field}')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で
    #     部分変更前に止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['head'].xMin = '3'
        before = set(font.keys())
        expect_th070("make_plan後 head.xMin='3' -> apply TH070",
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'head.xMin')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = TTFont(base, recalcBBoxes=False)
        delattr(font['head'], 'modified')
        expect_th070('make_plan迂回 head.modified属性欠落 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'head.modified')

    # --- 生 head が固定長54Bでないファイルも TH070 ---
    # 是正前は open_input を素通りし未捕捉 struct.error /
    # AssertionError となった。
    for new_len in (0, 20, 53, 55, 60):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(patch_head(
                Path(base).read_bytes(), new_len=new_len))
            expect_th070(f'ファイル head長{new_len}B '
                         '-> open_input TH070',
                         lambda: mp.open_input(bad_path), 'head')
            expect_th070(f'ファイル head長{new_len}B '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad_path, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'head')
    # 56B でも末尾がゼロでなければ TH070。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        bad_path = str(Path(td) / 'bad.ttf')
        Path(bad_path).write_bytes(patch_head(
            Path(base).read_bytes(), new_len=56,
            writes=[(54, '>B', 1)]))
        expect_th070('ファイル head長56B末尾非ゼロ '
                     '-> open_input TH070',
                     lambda: mp.open_input(bad_path), 'head')
    # fontDirectionHint 列挙値外のファイルも TH070
    # (是正前は不正値のまま出力されていた)。
    for value in (5, -3):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(patch_head(
                Path(base).read_bytes(),
                writes=[(48, '>h', value)]))
            expect_th070(f'ファイル fontDirectionHint={value} '
                         '-> modify_source TH070',
                         lambda: srcmod.modify_source(
                             bad_path, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), GLYPH_SRC),
                         'head.fontDirectionHint')

    # --- 型範囲内の宣言・既存受理は従来どおり ---
    # 末尾ゼロ2バイトの56B形は受理され54Bへ正規化される。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        path = str(Path(td) / 'in.ttf')
        Path(path).write_bytes(patch_head(
            Path(base).read_bytes(), new_len=56,
            writes=[(54, '>H', 0)]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('ファイル head長56B末尾ゼロ -> 受理・54B出力',
              len(mp.table_bytes(out, 'head')) == 54)
    # 生 created=0・uint32 超過は fontTools 展開時正規化で
    # 受理される (システムフォントに created=0 が7件)。
    for label, raw_created in (('created=0', 0),
                               ('created uint32超過',
                                2 ** 40 + 2082840000)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            path = str(Path(td) / 'in.ttf')
            Path(path).write_bytes(patch_head(
                Path(base).read_bytes(),
                writes=[(20, '>Q', raw_created)]))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = TTFont(out, recalcBBoxes=False)['head'].created
            check(f'ファイル {label} -> 受理・正規化保持',
                  got == 2082840000, f'(got={got})')
    # 予約ビット・lowestRecPPEM=0・fontDirectionHint=-2 は
    # ファイル経路で保持される。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        path = str(Path(td) / 'in.ttf')
        Path(path).write_bytes(patch_head(
            Path(base).read_bytes(),
            writes=[(16, '>H', 0xFFFF), (44, '>H', 0xFFFF),
                    (46, '>H', 0), (48, '>h', -2)]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        h = TTFont(out, recalcBBoxes=False)['head']
        check('ファイル flags/macStyle=0xFFFF・ppem=0・'
              'fontDirectionHint=-2 -> 保持',
              (h.flags, h.macStyle, h.lowestRecPPEM,
               h.fontDirectionHint) == (0xFFFF, 0xFFFF, 0, -2))
    # 直接 TTFont の境界値・設計値は受理される。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for field, value in (
                ('fontRevision', -0.5),
                ('fontRevision', 32767.0 + 65535 / 65536),
                ('fontRevision', -32768.0),
                ('checkSumAdjustment', 0),
                ('checkSumAdjustment', 0xFFFFFFFF),
                ('created', 0), ('modified', 0xFFFFFFFF),
                ('lowestRecPPEM', 0),
                ('fontDirectionHint', -2),
                ('indexToLocFormat', 0)):
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['head'], field, value)
            try:
                mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
                check(f'head.{field}={value!r} -> 受理', True)
            except Exception as e:
                check(f'head.{field}={value!r} -> 受理', False,
                      f'({type(e).__name__}: {e})')
        # bbox 宣言が実態を包含しない形は compiler57 の
        # 実態修復が従来どおり効く。
        font = TTFont(base, recalcBBoxes=False)
        font['head'].xMin = 5000
        font['head'].xMax = -5000
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        check('head bbox逆転宣言 -> 実態修復 (100/924)',
              (font['head'].xMin, font['head'].xMax) == (100, 924),
              f"({font['head'].xMin}, {font['head'].xMax})")

    # --- stub 単体 ---
    def stub_head(**over):
        values = {'fontRevision': 1.0}
        values.update({f: max(lo, 0) for f, lo, _hi in INT_FIELDS})
        values.update(over)
        return SimpleNamespace(**values)

    check('stub 正常13欄 -> 受理',
          mp._check_head_other_fields(
              {'head': stub_head(indexToLocFormat=1)}) is None)
    expect_th070('stub head欠落 -> TH070',
                 lambda: mp._check_head_other_fields({}), 'head')
    missing = stub_head()
    del missing.flags
    expect_th070('stub head.flags属性欠落 -> TH070',
                 lambda: mp._check_head_other_fields(
                     {'head': missing}),
                 'head.flags')
    for field, value in (('fontDirectionHint', 3),
                         ('indexToLocFormat', 2),
                         ('fontRevision', 1.1),
                         ('created', True)):
        expect_th070(f'stub head.{field}={value!r} -> TH070',
                     lambda field=field, value=value:
                     mp._check_head_other_fields(
                         {'head': stub_head(**{field: value})}),
                     f'head.{field}')

    # --- 正常入力は不変、lazy 実体化なし ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        h = TTFont(out, recalcBBoxes=False)['head']
        check('正常入力 modify_source -> head他欄正常',
              h.fontDirectionHint == 2
              and h.indexToLocFormat in (0, 1)
              and all(lo <= getattr(h, f) <= hi
                      for f, lo, hi in INT_FIELDS))
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_head_other_fields(font)
        check('lazy 検査で head・hmtx 実体化なし',
              font.tables.get('head') is None
              and font.tables.get('hmtx') is None)
    # 実フォント: head他欄正常・lazy head/hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} head他欄検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_head_other_fields(font)
        unmaterialized = (font.tables.get('head') is None
                          and font.tables.get('hmtx') is None)
        h = font['head']
        check(f'{label} head他欄正常・head/hmtx実体化なし',
              unmaterialized
              and isinstance(h.fontRevision, float)
              and all(isinstance(getattr(h, f), int)
                      and lo <= getattr(h, f) <= hi
                      for f, lo, hi in INT_FIELDS))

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
