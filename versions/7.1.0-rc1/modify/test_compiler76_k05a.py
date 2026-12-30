#!/usr/bin/env python3
"""compiler76 系統A: 残FAIL縮小。

post 形式別内容の切断・構造不正。compiler72 は formatType の
形・値と生 post 32B未満、compiler75 は形式2.0 の numGlyphs
欄と形式4.0 の長さを閉じたが、形式別内容そのものは残FAIL
だった。実測 (是正前): 形式2.0 の名前索引列切断 (長さ
34〜39B) は open_input を素通りし modify_file が未捕捉
TTLibError/AttributeError、追加名の切断と名前索引の範囲外
(258・999・65535 で追加名なし)・空の追加名・長さ欄の超過は
グリフ名が黙って glyphNNNNN 化して出力され、索引が指さない
追加名・内容末尾の余分バイト・形式1.0/3.0 の32B超過分は
保存時に黙って破棄され、追加名が標準名と重なる形は標準
索引へ黙って正規化され、形式1.0 で numGlyphs が258を超える
形はグリフ順全体が cmap 由来の名へ黙って化けた。直接
TTFont の形式2.0 で extraNames/mapping の形不正 (文字列・
None・属性欠落・非文字列要素・256文字以上・latin-1 で
書けない名・非辞書 mapping 等) は保存時に未捕捉例外か
黙った正規化・無視・glyphNNNNN 化となった。

是正は、生形式2.0 の名前索引列・追加名 (Pascal 文字列) が
厳密に読め空でなく標準名と重ならず末尾余分バイトが無い
こと、生形式1.0・3.0 が固定長32Bであること、形式1.0 の
numGlyphs が258以下であること、実体化済み形式2.0 の
extraNames/mapping の形が書ける形であることを TH070 で
止めることである。重複グリフ名・追加名 (LiberationSerif
系に実在)、索引重複、実体化済み未使用追加名、空白・記号・
latin-1 非ASCII名、mapping による付け替え、形式1.0・3.0・
4.0 の既存受理は従来どおり受理する。判定は open_input・
make_plan・apply_modify・plan_bases (generate_payload
経由)・program_from_source の全入口で glyphOrder 導出より
前に行い、make_plan 後破壊・make_plan 迂回でも部分変更前
に止める。lazy 入力は生バイト列だけを見て post・hmtx を
実体化しない。正常入力の生成バイトは不変である (システム
の glyf フォント1,844件は形式2.0 の1,843件が全件厳密に
読め、形式3.0 の1件は32B)。

残FAIL: post ヘッダ他欄 (italicAngle 等) の形・範囲、
post.glyphOrder 一時属性・font.glyphOrder=None・空名/重複
グリフ順の実態、実体化済み post での numGlyphs 欄不整合
(欄を保持しないため証明不能)、loca の値自体、cmap の
参照先欠落、必須テーブル内容の構造不正全般の残り、後方
ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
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


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build(path, glyphs):
    fullfont.make(path, [(n, c, RECT) for n, c in glyphs],
                  [1000] * len(glyphs), lsbs=[100] * len(glyphs))


def build_base(path):
    build(path, [('H', 0x48), ('A', 0x41)])


def build_custom(path):
    # post 形式2.0: 索引 (0, 258, 259) + \x03foo\x06barbaz (51B)
    build(path, [('foo', 0x48), ('barbaz', 0x41)])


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
                writes=(), writes_bytes=()) -> bytes:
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
        for off, raw in writes_bytes:
            data[offset + off:offset + off + len(raw)] = raw
        if new_len is not None:
            length = new_len
            data[entry + 12:entry + 16] = struct.pack('>I', length)
        checksum = mp._table_checksum(bytes(data), tag,
                                      offset, length)
        data[entry + 4:entry + 8] = struct.pack('>I', checksum)
        return bytes(data)
    raise AssertionError(f'{tag} テーブルがない')


def write_bad(td, builder, mutator):
    base = str(Path(td) / 'base.ttf')
    builder(base)
    bad = str(Path(td) / 'bad.ttf')
    Path(bad).write_bytes(mutator(Path(base).read_bytes()))
    return bad


def main() -> int:
    # --- ファイル: 形式2.0 名前索引列の切断 ---
    # 是正前は未捕捉 TTLibError/AttributeError だった。
    for new_len in (34, 35, 36, 37, 38, 39):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, build_base, lambda d, n=new_len:
                            patch_table(d, 'post', new_len=n))
            expect_th070(f'ファイル post形式2.0長{new_len}B '
                         '(索引列切断) -> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post', '名前索引列')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_base, lambda d:
                        patch_table(d, 'post', new_len=36))
        expect_th070('ファイル post索引列切断 -> open_input TH070',
                     lambda: mp.open_input(bad), 'post')

    # --- ファイル: 形式2.0 追加名の切断 ---
    # 是正前はグリフ名が黙って glyphNNNNN 化して出力された。
    for new_len in range(40, 51):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, build_custom, lambda d, n=new_len:
                            patch_table(d, 'post', new_len=n))
            expect_th070(f'ファイル post形式2.0長{new_len}B '
                         '(追加名切断) -> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post', '追加名')

    # --- ファイル: 名前索引の範囲外・空名・長さ超過 ---
    for index in (258, 259, 999, 65535):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, build_base, lambda d, v=index:
                            patch_table(d, 'post',
                                        writes=[(36, '>H', v)]))
            expect_th070(f'ファイル post名前索引{index} '
                         '(追加名なし) -> open_input TH070',
                         lambda: mp.open_input(bad), 'post', '追加名')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d:
                        patch_table(d, 'post',
                                    writes=[(36, '>H', 260)]))
        expect_th070('ファイル post名前索引260 (追加名2件) '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'post', '追加名')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d:
                        patch_table(d, 'post',
                                    writes=[(40, '>B', 0)]))
        expect_th070('ファイル post追加名が空 -> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'post', '空')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d:
                        patch_table(d, 'post',
                                    writes=[(40, '>B', 200)]))
        expect_th070('ファイル post追加名長さ超過 '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'post', '追加名')

    # --- ファイル: 標準名と重なる追加名・未使用追加名・
    #     末尾余分バイト (是正前は黙った正規化・破棄) ---
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d: patch_table(
            d, 'post',
            writes_bytes=[(40, b'\x01H\x04fooo\x03bar')]))
        # compiler180 (F7): 追加名=標準名は名前保存的正規化として
        # 受理へ変更 (IPA フォント誤拒否)。この構築形は末尾余分
        # バイトのため引き続き TH070 である。
        expect_th070('ファイル post追加名が標準名H+末尾余分 '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'post', '末尾余分')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d: patch_table(
            d, 'post', writes=[(36, '>H', 43), (38, '>H', 36)]))
        expect_th070('ファイル post未使用追加名 '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'post', '余分')
    for extra in (1, 3):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, build_custom, lambda d, e=extra:
                            patch_table(d, 'post', new_len=51 + e))
            expect_th070(f'ファイル post末尾余分{extra}B '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post', '余分')

    # --- ファイル: 形式1.0・3.0 の32B超過 (黙った破棄) ---
    for fmt in (0x00010000, 0x00030000):
        for new_len in (33, 40):
            with tempfile.TemporaryDirectory() as td:
                bad = write_bad(td, build_base, lambda d, f=fmt,
                                n=new_len: patch_table(
                                    d, 'post', new_len=n,
                                    writes=[(0, '>I', f)]))
                expect_th070(f'ファイル post形式{fmt >> 16}.0長'
                             f'{new_len}B -> modify_file TH070',
                             lambda: mp.modify_file(
                                 bad, str(Path(td) / 'o.ttf'),
                                 mp.ModifyConfig(), mp.Payload()),
                             'post', '固定長32B')

    # --- ファイル: 形式1.0 で numGlyphs>258 (黙った改名) ---
    for count, ok in ((257, True), (258, False)):
        # .notdef を含め 258 / 259 グリフ
        with tempfile.TemporaryDirectory() as td:
            path = str(Path(td) / 'many.ttf')
            build(path, [(f'g{i}', 0x100 + i)
                         for i in range(count)])
            Path(path).write_bytes(patch_table(
                Path(path).read_bytes(), 'post', new_len=32,
                writes=[(0, '>I', 0x00010000)]))
            out = str(Path(td) / 'o.ttf')
            if ok:
                mp.modify_file(path, out, mp.ModifyConfig(),
                               mp.Payload())
                got = TTFont(out, recalcBBoxes=False)
                check('ファイル post形式1.0 numGlyphs=258 '
                      '-> 受理',
                      got['post'].formatType == 1.0
                      and len(got.getGlyphOrder()) == 258)
            else:
                expect_th070('ファイル post形式1.0 numGlyphs=259 '
                             '-> modify_file TH070',
                             lambda: mp.modify_file(
                                 path, out, mp.ModifyConfig(),
                                 mp.Payload()),
                             'post', '258')

    # --- 直接 TTFont: extraNames の形不正 ---
    # 是正前は保存時に未捕捉例外・黙った正規化だった。
    def direct_font(td):
        base = str(Path(td) / 'base.ttf')
        build(base, [('foo', 0x48), ('A', 0x41)])
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        return font

    for label, value in (('文字列', 'foo'), ('None', None),
                         ('非文字列要素', [123]),
                         ('空文字列要素', ['']),
                         ('256文字', ['x' * 256, 'foo']),
                         ('latin-1外', ['あ'])):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            font['post'].extraNames = value
            before = set(font.keys())
            expect_th070(f'post.extraNames {label} '
                         '-> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'post.extraNames')
            check(f'post.extraNames {label} で値・テーブル集合不変',
                  font['post'].extraNames == value
                  and set(font.keys()) == before
                  and font.getGlyphOrder()
                  == ['.notdef', 'foo', 'A'])
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        delattr(font['post'], 'extraNames')
        expect_th070('post.extraNames属性欠落 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'post.extraNames')

    # --- 直接 TTFont: mapping の形不正 ---
    for label, value in (('文字列', 'x'),
                         ('リスト', [('foo', 'bar')]),
                         ('非文字列値', {'foo': 123}),
                         ('空文字列値', {'foo': ''}),
                         ('300文字値', {'foo': 'x' * 300}),
                         ('latin-1外値', {'foo': 'あ'}),
                         ('非文字列キー', {123: 'bar'}),
                         ('空キー', {'': 'bar'})):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            font['post'].mapping = value
            expect_th070(f'post.mapping {label} '
                         '-> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'post.mapping')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        delattr(font['post'], 'mapping')
        expect_th070('post.mapping属性欠落 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'post.mapping')

    # --- 他入口でも TH070 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['post'].extraNames = None
        expect_th070('post.extraNames=None -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     'post.extraNames')
        expect_th070('post.extraNames=None '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     'post.extraNames')
        expect_th070('post.extraNames=None '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     'post.extraNames')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, build_custom, lambda d:
                        patch_table(d, 'post', new_len=44))
        expect_th070('ファイル post追加名切断 '
                     '-> generate_payload TH070',
                     lambda: gen.generate_payload(
                         TTFont(bad, lazy=True,
                                recalcBBoxes=False),
                         mp.ModifyConfig(), gen.Program()),
                     'post')
        expect_th070('ファイル post追加名切断 '
                     '-> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         TTFont(bad, lazy=True,
                                recalcBBoxes=False), GLYPH_SRC),
                     'post')
        expect_th070('ファイル post追加名切断 '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     'post')

    # --- make_plan 後破壊・make_plan 迂回でも部分変更前 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['post'].extraNames = None
        before = set(font.keys())
        expect_th070('make_plan後 post.extraNames=None '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(font, cfg, payload, plan),
                     'post.extraNames')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font['post'].mapping = {'foo': ''}
        before = set(font.keys())
        expect_th070('make_plan迂回 post.mapping空値 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(font, cfg, payload, plan),
                     'post.mapping')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_custom(base)
        mp.modify_file(base, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)
        check('正常形式2.0 (追加名あり) -> 受理・名保持',
              got.getGlyphOrder() == ['.notdef', 'foo', 'barbaz'])
    with tempfile.TemporaryDirectory() as td:
        # 索引257 (標準名の最後) は受理
        path = write_bad(td, build_base, lambda d: patch_table(
            d, 'post', writes=[(36, '>H', 257)]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)
        check('post名前索引257 -> 受理',
              got.getGlyphOrder() == ['.notdef', 'dcroat', 'A'])
    with tempfile.TemporaryDirectory() as td:
        # 重複した追加名 (両方参照) は受理 (実フォントに実在)
        base = str(Path(td) / 'base.ttf')
        build(base, [('foo', 0x48), ('qux', 0x41)])
        path = str(Path(td) / 'in.ttf')
        Path(path).write_bytes(patch_table(
            Path(base).read_bytes(), 'post',
            writes_bytes=[(45, b'foo')]))
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)
        check('post重複追加名 foo/foo -> 受理',
              got.getGlyphOrder() == ['.notdef', 'foo', 'foo#1'])
    for label, byte in (('非ASCII', 0xFF), ('空白', 0x20),
                        ('スラッシュ', 0x2F)):
        with tempfile.TemporaryDirectory() as td:
            path = write_bad(td, build_custom, lambda d, b=byte:
                             patch_table(d, 'post',
                                         writes=[(41, '>B', b)]))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = TTFont(out, recalcBBoxes=False)
            check(f'post追加名に{label} -> 受理・保持',
                  got.getGlyphOrder()[1]
                  == bytes([byte]).decode('latin-1') + 'oo')
    for label, fmt, new_len in (('形式1.0', 0x00010000, 32),
                                ('形式3.0', 0x00030000, 32),
                                ('形式4.0厳密長', 0x00040000, 38)):
        with tempfile.TemporaryDirectory() as td:
            path = write_bad(td, build_base, lambda d, f=fmt,
                             n=new_len: patch_table(
                                 d, 'post', new_len=n,
                                 writes=[(0, '>I', f)]))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = TTFont(out, recalcBBoxes=False)
            check(f'post{label} -> 受理',
                  got['post'].formatType == fmt / 65536
                  and len(got.getGlyphOrder()) == 3)
    # 実体化済みの既存受理: tuple・空列・未使用名・重複・
    # 255文字・mapping 付け替え
    for label, mutate, want in (
            ('extraNames tuple',
             lambda p: setattr(p, 'extraNames', ('foo',)),
             ['.notdef', 'foo', 'A']),
            ('extraNames空列',
             lambda p: setattr(p, 'extraNames', []),
             ['.notdef', 'foo', 'A']),
            ('extraNames未使用名',
             lambda p: setattr(p, 'extraNames',
                               ['unused', 'foo']),
             ['.notdef', 'foo', 'A']),
            ('extraNames重複',
             lambda p: setattr(p, 'extraNames', ['foo', 'foo']),
             ['.notdef', 'foo', 'A']),
            ('extraNames255文字',
             lambda p: setattr(p, 'extraNames',
                               ['x' * 255, 'foo']),
             ['.notdef', 'foo', 'A']),
            # compiler90 追随: 付け替え先 bar は標準名のため
            # 元の追加名 foo が末尾未使用となり出力が末尾余分
            # バイトで再入力 TH070 になる形だった。付け替え
            # 自体の受理という意図は不変で、非標準名へ寄せる。
            ('mapping付け替え',
             lambda p: setattr(p, 'mapping', {'foo': 'qux'}),
             ['.notdef', 'qux', 'A'])):
        with tempfile.TemporaryDirectory() as td:
            font = direct_font(td)
            mutate(font['post'])
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            mp.apply_modify(font, cfg, payload, plan)
            out = str(Path(td) / 'o.ttf')
            font.save(out)
            got = TTFont(out, recalcBBoxes=False)
            check(f'{label} -> 受理', got.getGlyphOrder() == want)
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
    check('stub 正常形式2.0 -> 受理',
          mp._check_post_content(
              {'post': SimpleNamespace(
                  formatType=2.0, extraNames=['foo'],
                  mapping={})}) is None)
    check('stub 形式3.0 (extraNames無し) -> 受理',
          mp._check_post_content(
              {'post': SimpleNamespace(formatType=3.0)}) is None)
    check('stub 形式4.0 -> 受理 (長さは compiler75)',
          mp._check_post_content(
              {'post': SimpleNamespace(formatType=4.0)}) is None)
    check('stub 形式不正 -> compiler72 へ委譲 (受理扱い)',
          mp._check_post_content(
              {'post': SimpleNamespace(formatType=5.0)}) is None)
    expect_th070('stub post欠落 -> TH070',
                 lambda: mp._check_post_content({}), 'post')
    expect_th070('stub extraNames欠落 -> TH070',
                 lambda: mp._check_post_content(
                     {'post': SimpleNamespace(
                         formatType=2.0, mapping={})}),
                 'post.extraNames')
    expect_th070('stub mapping欠落 -> TH070',
                 lambda: mp._check_post_content(
                     {'post': SimpleNamespace(
                         formatType=2.0, extraNames=[])}),
                 'post.mapping')
    expect_th070('stub 形式1.0 numGlyphs=300 -> TH070',
                 lambda: mp._check_post_content(
                     {'post': SimpleNamespace(formatType=1.0),
                      'maxp': SimpleNamespace(numGlyphs=300)}),
                 'post', '258')

    # --- lazy 実体化なし・実フォント ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_custom(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_post_content(font)
        check('lazy 検査で post・hmtx 実体化なし',
              font.tables.get('post') is None
              and font.tables.get('hmtx') is None)
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} post内容検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_post_content(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('hmtx') is None)
        num = font['maxp'].numGlyphs
        check(f'{label} post内容正常・実体化なし',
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
