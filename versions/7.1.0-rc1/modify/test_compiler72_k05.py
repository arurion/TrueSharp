#!/usr/bin/env python3
"""compiler72: 残FAIL縮小 (系統A)。

post 形式欄 (formatType) の不正。compiler62〜71 は
宣言・長さ・テーブル対・必須テーブル全般・metrics 辞書の
グリフ欠落・値の形/範囲・unitsPerEm の形/範囲・head
固定値欄・head/maxp 版数欄を是正したが、必須テーブル
内容の構造不正全般は残FAILだった。実測 (是正前):
post.formatType=0.0・2.5・5.0・文字列・None・属性欠落の
直接 TTFont は全入口を素通りし保存時に未捕捉
TTLibError/TypeError/KeyError となり、int 2 は 2.0、
True は 1.0 として黙って出力されグリフ名が化けた。
チェックサム整合した formatType=0.0・5.0・2.5・
2.000015… のファイルも open_input を素通りし
modify_file・modify_source が未捕捉 TTLibError となり、
生 post が固定ヘッダ長32B未満のファイルも同様だった
(安全側でない既存受理)。

是正は、post.formatType が 1.0・2.0・3.0・4.0 の float
でない形 (bool・int の取り違え・文字列・None・属性欠落
含む) と生 post が32B未満の形を TH070 で止めることで
ある。1.0・2.0・3.0 は OpenType の形式、4.0 は Apple
形式で fontTools が展開・再コンパイルでき従来も受理・
出力されていたため維持する。2.5 は Apple の旧形式だが
fontTools が展開も再コンパイルもできず現行経路では
未捕捉例外になる形であり、変換して継続する根拠が無い。
形式が読めない post はグリフ順・グリフ名の解釈を信頼
できず、固定形式へ書き換えればグリフ名が化けるため
構造として読めない入力とする (仕様5.7.1.4節、
compiler62〜71 と同扱い。新規診断コードなし)。判定は
open_input・make_plan・apply_modify・plan_bases
(generate_payload 経由)・program_from_source の全入口で
行い、make_plan 後に壊された形や make_plan を経ない
直接 apply_modify でも部分変更前に止める。未実体化の
lazy 入力は生バイト列だけを見て post・hmtx を実体化
しない。正常入力の生成バイトは不変である。

残FAIL: グリフ順が読めない形での metrics 欠落・値不正、
生バイト列が読めない形の hhea/vhea 宣言・長さ、末尾
余分バイト自体、必須テーブルが存在するが内容が構造
不正な形の全般検証 (個別是正済みの範囲を除く。head の
他欄・maxp 各欄・post の形式別内容の切断等)、後方
ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
非単点 FDEF ID、CVT 規範の本文明記、注釈なし素通り
(意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・
非0終了。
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


def broken_font(td, value):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    font['post'].formatType = value
    return font


def patch_post(data: bytes, fixed=None, new_len=None) -> bytes:
    """post の formatType / ディレクトリ長を差し替え、
    テーブルチェックサムを整合させる。"""
    data = bytearray(data)
    num_tables = struct.unpack('>H', data[4:6])[0]
    for i in range(num_tables):
        entry = 12 + 16 * i
        if data[entry:entry + 4] != b'post':
            continue
        offset, length = struct.unpack('>II', data[entry + 8:entry + 16])
        if fixed is not None:
            data[offset:offset + 4] = struct.pack('>I', fixed)
        if new_len is not None:
            length = new_len
            data[entry + 12:entry + 16] = struct.pack('>I', length)
        checksum = mp._table_checksum(bytes(data), 'post', offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError('post テーブルがない')


def main() -> int:
    # --- post.formatType 不正: make_plan 冒頭で TH070 ---
    # 是正前は素通りして保存時に未捕捉例外、または黙った
    # 正規化 (int 2 -> 2.0、True -> 1.0 でグリフ名が化ける)
    # だった。
    bad = [0.0, 2.5, 5.0, -1.0, 2, True, '2.0', None]
    for value in bad:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            before = set(font.keys())
            expect_th070(
                f'post.formatType={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'post.formatType')
            check(f'post.formatType={value!r} で値・テーブル集合不変',
                  font['post'].formatType == value
                  and set(font.keys()) == before)
    # --- 属性欠落 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        delattr(font['post'], 'formatType')
        expect_th070('post.formatType属性欠落 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'post.formatType')

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for value in (0.0, 2.5):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'post.formatType={value!r} -> plan_bases TH070',
                lambda: mp.plan_bases(font, mp.ModifyConfig(),
                                      False),
                'post.formatType')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'post.formatType={value!r} '
                '-> generate_payload TH070',
                lambda: gen.generate_payload(
                    font, mp.ModifyConfig(), gen.Program()),
                'post.formatType')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'post.formatType={value!r} '
                '-> program_from_source TH070',
                lambda: srcmod.program_from_source(
                    font, GLYPH_SRC, mp.ModifyConfig()),
                'post.formatType')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['post'].formatType = 5.0
        before = set(font.keys())
        expect_th070('make_plan後 post.formatType=5.0 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'post.formatType')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 0.0)
        expect_th070('make_plan迂回 post.formatType=0.0 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'post.formatType')

    # --- ファイル経路も TH070 (是正前は open_input を素通りし
    #     modify_file・modify_source が未捕捉 TTLibError) ---
    for fixed in (0x00000000, 0x00028000, 0x00050000, 0x00020001):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(
                patch_post(Path(base).read_bytes(), fixed=fixed))
            expect_th070(
                f'ファイル post.formatType={fixed / 65536!r} '
                '-> open_input TH070',
                lambda: mp.open_input(bad_path),
                'post.formatType')
            expect_th070(
                f'ファイル post.formatType={fixed / 65536!r} '
                '-> modify_file TH070',
                lambda: mp.modify_file(
                    bad_path, str(Path(td) / 'o.ttf'),
                    mp.ModifyConfig(), mp.Payload()),
                'post.formatType')
            expect_th070(
                f'ファイル post.formatType={fixed / 65536!r} '
                '-> modify_source TH070',
                lambda: srcmod.modify_source(
                    bad_path, str(Path(td) / 'o2.ttf'),
                    mp.ModifyConfig(), GLYPH_SRC),
                'post.formatType')
    # --- 生 post が固定ヘッダ長32B未満のファイルも TH070 ---
    for new_len in (0, 20, 31):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            bad_path = str(Path(td) / 'bad.ttf')
            Path(bad_path).write_bytes(
                patch_post(Path(base).read_bytes(), new_len=new_len))
            expect_th070(
                f'ファイル post長{new_len}B -> open_input TH070',
                lambda: mp.open_input(bad_path),
                'post')
            expect_th070(
                f'ファイル post長{new_len}B -> modify_file TH070',
                lambda: mp.modify_file(
                    bad_path, str(Path(td) / 'o.ttf'),
                    mp.ModifyConfig(), mp.Payload()),
                'post')

    # --- 正常形式は従来どおり受理・保持 (1.0・3.0・4.0 含む) ---
    # compiler90 追随: 形式1.0 の正常形はグリフ順が標準名列
    # そのものである形であり、H・A のまま形式だけ変えた形は
    # 保存時に名が化けるため TH070 になった。形式値の受理と
    # いう意図は不変で、フィクスチャを正常形へ寄せる。
    for value in (1.0, 2.0, 3.0, 4.0):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            if value == 1.0:
                _order = font.getGlyphOrder()
                glyf = font['glyf']
                _hmtx = font['hmtx']
                _cmap = font['cmap']
                font.glyphOrder = ['.notdef', '.null',
                                   'nonmarkingreturn']
                glyf.glyphs['.null'] = glyf.glyphs.pop('H')
                glyf.glyphs['nonmarkingreturn'] = \
                    glyf.glyphs.pop('A')
                if hasattr(glyf, 'glyphOrder'):
                    glyf.glyphOrder = list(font.glyphOrder)
                hmtx = font['hmtx']
                hmtx.metrics['.null'] = hmtx.metrics.pop('H')
                hmtx.metrics['nonmarkingreturn'] = \
                    hmtx.metrics.pop('A')
                for sub in font['cmap'].tables:
                    for cp, name in list(sub.cmap.items()):
                        sub.cmap[cp] = {'H': '.null',
                                        'A': 'nonmarkingreturn'}.get(
                                            name, name)
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            mp.apply_modify(font, cfg, payload, plan)
            out = str(Path(td) / 'o.ttf')
            font.save(out)
            saved = TTFont(out, recalcBBoxes=False)
            check(f'正常形式 post.formatType={value!r} -> 保持',
                  saved['post'].formatType == value)
    # compiler75 追随: 形式4.0 は長さが 32+2*numGlyphs
    # (3グリフで38B) でなければ numGlyphs との不整合として
    # TH070 になるため、正常形式のフィクスチャは各形式の
    # 厳密長で作る (形式値の受理という意図は不変で、長さ
    # 不整合の受理を期待していた分だけ計上を強める)。
    for fixed, exact_len in ((0x00010000, 32),
                             (0x00030000, 32),
                             (0x00040000, 38)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            path = str(Path(td) / 'in.ttf')
            Path(path).write_bytes(
                patch_post(Path(base).read_bytes(), fixed=fixed,
                           new_len=exact_len))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            saved = TTFont(out, recalcBBoxes=False)
            check(f'ファイル正常形式 {fixed / 65536!r} '
                  '-> modify_file 保持',
                  saved['post'].formatType == fixed / 65536)

    # --- stub 単体 ---
    check('stub 正常形式 -> 受理',
          mp._check_post_format(
              {'post': SimpleNamespace(formatType=2.0)}) is None)
    expect_th070('stub post欠落 -> TH070',
                 lambda: mp._check_post_format({}),
                 'post')
    expect_th070('stub post.formatType属性欠落 -> TH070',
                 lambda: mp._check_post_format(
                     {'post': SimpleNamespace()}),
                 'post.formatType')
    expect_th070('stub post.formatType=2 (int) -> TH070',
                 lambda: mp._check_post_format(
                     {'post': SimpleNamespace(formatType=2)}),
                 'post.formatType')
    expect_th070('stub post.formatType=True -> TH070',
                 lambda: mp._check_post_format(
                     {'post': SimpleNamespace(formatType=True)}),
                 'post.formatType')
    expect_th070('stub post.formatType=2.5 -> TH070',
                 lambda: mp._check_post_format(
                     {'post': SimpleNamespace(formatType=2.5)}),
                 'post.formatType')

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        saved = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> post形式保持',
              saved['post'].formatType == 2.0)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_post_format(font)
        check('lazy 検査で post・hmtx 実体化なし',
              font.tables.get('post') is None
              and font.tables.get('hmtx') is None)
    # 実フォント: post形式正常・lazy post/hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} post形式検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_post_format(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('hmtx') is None)
        check(f'{label} post形式正常・post/hmtx実体化なし',
              unmaterialized
              and font['post'].formatType in (1.0, 2.0, 3.0, 4.0))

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
