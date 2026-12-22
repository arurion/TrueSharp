#!/usr/bin/env python3
"""compiler73 系統A: 残FAIL縮小。

maxp 各欄 (numGlyphs 以外の13欄) の形・範囲の不正。
compiler62〜72 は宣言・長さ・テーブル対・必須テーブル
全般・metrics 辞書のグリフ欠落・値の形/範囲・
unitsPerEm の形/範囲・head 固定値欄・head/maxp 版数欄・
post 形式欄を是正したが、必須テーブル内容の構造不正
全般は残FAILだった。実測 (是正前): 直接 TTFont で
maxPoints 等13欄を負・65536以上・True・float・文字列・
None・属性欠落にすると、make_plan・plan_bases・
generate_payload・program_from_source の多くを素通りし、
apply_modify の maxp 再計算段 (部分変更の後) や保存時に
未捕捉 TypeError/AttributeError/struct.error となった。
負・True・float の一部は max(既存値, 実態) の実態修復に
紛れて黙って正規化され、maxZones の負・65536以上は
1..2 へ、maxSizeOfInstructions の全不正形と replace 時
の maxFunctionDefs・maxStorage の一部は上書きで黙って
消えた。maxStorage の文字列・None・属性欠落は
plan_bases・program_from_source でも未捕捉例外となった。
チェックサム整合した生 maxp が固定長32Bでないファイル
(切断・過長) も open_input を素通りし、版数検査の
実体化で未捕捉 struct.error/AssertionError となった
(安全側でない既存受理)。

是正は、13欄が 0..65535 の整数でない形 (bool・float・
文字列・None・属性欠落含む) と生 maxp が32Bでない形を
TH070 で止めることである。上書き・実態修復で結果が
定まる欄でも形の取り違えは compiler68〜72 と同じ境界
で止める (計画・ソース変換の入口では再計算されず
素通りするため)。一方 uint16 範囲内の宣言値は従来
どおり受理し、実態より小さい宣言 (0 を含む) の実態
修復・再計算 (compiler48〜56 等)、maxZones の 0・
3〜65535 の 1..2 正規化 (compiler48)、大きい宣言の
保持は壊さない。判定は open_input・make_plan・
apply_modify・plan_bases (generate_payload 経由)・
program_from_source の全入口で、版数検査が maxp を
実体化する前に行い、make_plan 後に壊された形や
make_plan を経ない直接 apply_modify でも部分変更前に
止める。未実体化の lazy 入力は生バイト列だけを見て
maxp・hmtx を実体化しない。正常入力の生成バイトは
不変である (システムの glyf フォント1,844件は全件
maxp 長32B・版数 0x00010000、13欄は uint16 範囲内、
maxZones は 1 が146件・2 が1,698件)。

残FAIL: numGlyphs とグリフ実態の不整合、グリフ順が
読めない形での metrics 欠落・値不正、生バイト列が
読めない形の hhea/vhea 宣言・長さ、末尾余分バイト
自体、必須テーブルが存在するが内容が構造不正な形の
全般検証 (個別是正済みの範囲を除く。head の他欄・
post の形式別内容の切断等)、後方ジャンプ越し保持状態、
上界証明不能な動的添字/点番号、非単点 FDEF ID、CVT
規範の本文明記、注釈なし素通り (意図的維持)、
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
FIELDS = mp._MAXP_UINT16_FIELDS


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


def patch_maxp(data: bytes, new_len=None, field_index=None,
               value=None, version=None) -> bytes:
    """maxp のディレクトリ長 / 欄値 (numGlyphs の次から
    0 起点) を差し替え、チェックサムを整合させる。"""
    data = bytearray(data)
    num_tables = struct.unpack('>H', data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4] != b'maxp':
            continue
        offset, length = struct.unpack(
            '>II', data[entry + 8:entry + 16])
        if version is not None:
            data[offset:offset + 4] = struct.pack('>I', version)
        if field_index is not None:
            pos = offset + 6 + 2 * field_index
            data[pos:pos + 2] = struct.pack('>H', value)
        if new_len is not None:
            length = new_len
            data[entry + 12:entry + 16] = struct.pack('>I', length)
        checksum = mp._table_checksum(bytes(data), 'maxp',
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError('maxp テーブルがない')


def main() -> int:
    # --- 13欄 × 不正6形: make_plan 冒頭で TH070、値・
    #     テーブル集合不変 ---
    # 是正前は素通りして適用再計算段・保存時に未捕捉例外、
    # または実態修復・上書きに紛れて黙って正規化された。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for field in FIELDS:
            for value in (-1, 65536, True, 1.5, '3', None):
                font = TTFont(base, recalcBBoxes=False)
                setattr(font['maxp'], field, value)
                before = set(font.keys())
                try:
                    mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload())
                    check(f'maxp.{field}={value!r} '
                          '-> make_plan TH070', False,
                          '(受理された)')
                except mp.ModifyError as e:
                    check(f'maxp.{field}={value!r} '
                          '-> make_plan TH070・不変',
                          e.code == mp.TH070
                          and f'maxp.{field}' in e.message
                          and getattr(font['maxp'], field) == value
                          and set(font.keys()) == before,
                          f"({e.code}: {e.message})")
                except Exception as e:
                    check(f'maxp.{field}={value!r} '
                          '-> make_plan TH070', False,
                          f'(未捕捉 {type(e).__name__}: {e})')
        # --- 属性欠落 (13欄) ---
        for field in FIELDS:
            font = TTFont(base, recalcBBoxes=False)
            delattr(font['maxp'], field)
            expect_th070(f'maxp.{field}属性欠落 '
                         '-> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         f'maxp.{field}')

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for field, value in (('maxPoints', '3'),
                         ('maxStorage', 65536),
                         ('maxSizeOfInstructions', None)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['maxp'], field, value)
            expect_th070(f'maxp.{field}={value!r} '
                         '-> plan_bases TH070',
                         lambda: mp.plan_bases(
                             font, mp.ModifyConfig(), False),
                         f'maxp.{field}')
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['maxp'], field, value)
            expect_th070(f'maxp.{field}={value!r} '
                         '-> generate_payload TH070',
                         lambda: gen.generate_payload(
                             font, mp.ModifyConfig(), gen.Program()),
                         f'maxp.{field}')
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['maxp'], field, value)
            expect_th070(f'maxp.{field}={value!r} '
                         '-> program_from_source TH070',
                         lambda: srcmod.program_from_source(
                             font, GLYPH_SRC, mp.ModifyConfig()),
                         f'maxp.{field}')

    # --- replace で上書きされる欄の形不正も TH070 ---
    for field, value in (('maxFunctionDefs', '3'),
                         ('maxStorage', 65536),
                         ('maxSizeOfInstructions', None)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['maxp'], field, value)
            expect_th070(f'replace maxp.{field}={value!r} '
                         '-> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(mode='replace'),
                             mp.Payload()),
                         f'maxp.{field}')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で
    #     部分変更前に止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['maxp'].maxPoints = '3'
        before = set(font.keys())
        expect_th070('make_plan後 maxp.maxPoints=\'3\' '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'maxp.maxPoints')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = TTFont(base, recalcBBoxes=False)
        delattr(font['maxp'], 'maxStorage')
        expect_th070('make_plan迂回 maxp.maxStorage属性欠落 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'maxp.maxStorage')

    # --- 生 maxp が固定長32Bでないファイルも TH070 ---
    # 是正前は open_input を素通りし未捕捉 struct.error /
    # AssertionError となった。
    for new_len in (0, 6, 20, 31, 33, 40):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(patch_maxp(
                Path(base).read_bytes(), new_len=new_len))
            expect_th070(f'ファイル maxp長{new_len}B '
                         '-> open_input TH070',
                         lambda: mp.open_input(bad_path), 'maxp')
            expect_th070(f'ファイル maxp長{new_len}B '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad_path, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'maxp')
    for new_len in (20, 33):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(patch_maxp(
                Path(base).read_bytes(), new_len=new_len))
            expect_th070(f'ファイル maxp長{new_len}B '
                         '-> modify_source TH070',
                         lambda: srcmod.modify_source(
                             bad_path, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), GLYPH_SRC),
                         'maxp')

    # maxp 0.5 の短い形 (6B) は欄構成が異なるため本検査で
    # は触れず、版数検査 (compiler71) の TH070 に委ねる。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        bad_path = str(Path(td) / 'bad.ttf')
        Path(bad_path).write_bytes(patch_maxp(
            Path(base).read_bytes(), new_len=6,
            version=0x00005000))
        expect_th070('ファイル maxp 0.5形6B '
                     '-> open_input 版数TH070',
                     lambda: mp.open_input(bad_path),
                     'maxp.tableVersion')
    check('stub maxp 0.5形 -> 版数検査へ委ねる',
          mp._check_maxp_fields(
              {'maxp': SimpleNamespace(
                  tableVersion=0x00005000)}) is None)

    # --- uint16 範囲内の宣言は従来どおり受理・修復・保持 ---
    # 欄 index: 0=maxPoints, 4=maxZones,
    # 10=maxSizeOfInstructions。
    for index, value, field, want in (
            (4, 0, 'maxZones', 1), (4, 5, 'maxZones', 2),
            (4, 65535, 'maxZones', 2),
            (0, 0, 'maxPoints', 8),
            (0, 65535, 'maxPoints', 65535),
            (10, 60000, 'maxSizeOfInstructions', 0)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            path = str(Path(td) / 'in.ttf')
            Path(path).write_bytes(patch_maxp(
                Path(base).read_bytes(), field_index=index,
                value=value))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = getattr(TTFont(out, recalcBBoxes=False)['maxp'],
                          field)
            check(f'ファイル maxp.{field}={value} '
                  f'-> modify_file {want}',
                  got == want, f'(got={got})')
    # 小さい宣言の一括実態修復 (compiler48〜56) と
    # maxZones=2/twilight=0 の過剰保持は不変。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        for field in FIELDS:
            setattr(font['maxp'], field, 0)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        m = font['maxp']
        check('宣言0一括 -> 実態修復 (points8/contours2/zones1)',
              (m.maxPoints, m.maxContours, m.maxZones) == (8, 2, 1),
              f'({m.maxPoints}, {m.maxContours}, {m.maxZones})')
        font = TTFont(base, recalcBBoxes=False)
        font['maxp'].maxZones = 2
        font['maxp'].maxTwilightPoints = 0
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        check('maxZones=2/twilight=0 -> 過剰保持',
              font['maxp'].maxZones == 2)

    # --- stub 単体 ---
    normal = SimpleNamespace(**{f: 0 for f in FIELDS})
    check('stub 正常13欄 -> 受理',
          mp._check_maxp_fields({'maxp': normal}) is None)
    expect_th070('stub maxp欠落 -> TH070',
                 lambda: mp._check_maxp_fields({}), 'maxp')
    missing = SimpleNamespace(
        **{f: 0 for f in FIELDS if f != 'maxZones'})
    expect_th070('stub maxp.maxZones属性欠落 -> TH070',
                 lambda: mp._check_maxp_fields({'maxp': missing}),
                 'maxp.maxZones')
    for value in (True, 1.5, -1, 65536, '3', None):
        stub = SimpleNamespace(**{f: 0 for f in FIELDS})
        stub.maxStackElements = value
        expect_th070(f'stub maxp.maxStackElements={value!r} '
                     '-> TH070',
                     lambda stub=stub: mp._check_maxp_fields(
                         {'maxp': stub}),
                     'maxp.maxStackElements')

    # --- 正常入力は不変、lazy 実体化なし ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        m = TTFont(out, recalcBBoxes=False)['maxp']
        check('正常入力 modify_source -> maxp欄正常',
              m.maxPoints == 8 and m.maxZones in (1, 2)
              and all(0 <= getattr(m, f) <= 65535 for f in FIELDS))
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_maxp_fields(font)
        check('lazy 検査で maxp・hmtx 実体化なし',
              font.tables.get('maxp') is None
              and font.tables.get('hmtx') is None)
    # 実フォント: maxp欄正常・lazy maxp/hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} maxp欄検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_maxp_fields(font)
        unmaterialized = (font.tables.get('maxp') is None
                          and font.tables.get('hmtx') is None)
        m = font['maxp']
        check(f'{label} maxp欄正常・maxp/hmtx実体化なし',
              unmaterialized
              and all(isinstance(getattr(m, f), int)
                      and 0 <= getattr(m, f) <= 65535
                      for f in FIELDS))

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
