#!/usr/bin/env python3
"""compiler75 系統A: 残FAIL縮小。

numGlyphs とグリフ実態の不整合。候補3クラス (post 形式別
内容の切断・numGlyphs とグリフ実態の不整合・
indexToLocFormat と loca 実態の不整合) を実測し、グリフ
自体の黙った消失と壊れた出力に至る numGlyphs 不整合を
最も安全側でないとして選んだ。実測 (是正前): 実態3グリフ
(.notdef/H/A) で生 maxp.numGlyphs=2 のファイルは
modify_file を素通りし、グリフ A が出力から消え cmap の
U+0041 は存在しない glyph00002 を指したまま生成された
(numGlyphs=1 でも numberOfHMetrics を合わせれば H・A が
消えた)。numGlyphs=0 のファイルは open_input を素通りし
未捕捉 TTLibError、直接 TTFont の 0・実態超過・float・
文字列・None・属性欠落は全入口で未捕捉例外、-1 は壊れた
出力となった。直接 TTFont の numGlyphs=1・2・True は計画
入口を素通りし、結果は glyphOrder のキャッシュ有無で
変わった (未キャッシュではグリフ順が切り捨てられて
グリフが消え、キャッシュ済みでは保存時に実態へ黙って
修復された)。setGlyphOrder・font.glyphOrder 直接代入での
グリフ順切断もグリフ消失・未捕捉例外となった。post
形式2.0 の numGlyphs 欄が maxp と食い違う形は未捕捉例外
かグリフ名の黙った glyphNNNNN 化、形式4.0 の長さが
32+2*numGlyphs でない形は未捕捉例外か黙った改名・余分
バイト破棄、loca 長が indexToLocFormat×(numGlyphs+1) で
ない形は未捕捉 TTLibError、loca.locations の切断・属性
欠落は未捕捉 KeyError/AttributeError・過長は黙った
正規化、glyf 辞書からのグリフ欠落は未捕捉 KeyError で
あった (安全側でない既存受理)。post 切断の残り (名前
索引列・追加名) は未捕捉例外と改名、indexToLocFormat
反転は大半が既存 TH070 か未捕捉例外で止まっていた。

是正は、numGlyphs の形 (1..65535 の整数)、loca 長・
loca.locations 件数と indexToLocFormat・numGlyphs の
一致、生 post 形式2.0 の numGlyphs 欄 (欄自体の切断を
含む) と形式4.0 の長さの一致、キャッシュ済み
glyphOrder 件数と実体化済み glyf 辞書の欠落なしを
TH070 で止めることである。保存時に再計算されて結果が
定まる形でもキャッシュ状態で結果が変わる形は
compiler68〜74 と同じ境界で止める。一方、post 形式
1.0・3.0・形式4.0厳密長の既存受理、単独 .notdef
フォントは従来どおり受理する (グリフ順に無い余分な
glyf 辞書項目は当時既存受理だったが compiler93 で
TH070 となり、下の期待も追随した)。判定は open_input・make_plan・apply_modify・
plan_bases (generate_payload 経由)・program_from_source
の全入口で、glyphOrder を導出する段より前に行い、
make_plan 後破壊・make_plan 迂回でも部分変更前に
止める。generate_payload 直接呼出しでも統合工程で
getGlyphOrder より前に同じ検査を行い、numGlyphs 自体の
形不正 (0・非整数・属性欠落) も TH070 とする。
未実体化の lazy 入力は生テーブルの長さと先頭だけを見て
head・maxp・loca・post・hmtx を実体化しない。正常入力
の生成バイトは不変である (システムの glyf フォント
1,844件は全件 loca 長が宣言形式×(numGlyphs+1) と一致、
post 形式2.0 の1,843件は numGlyphs 欄が maxp と一致、
形式3.0 の1件は長さ32B)。

残FAIL: post 形式2.0 の名前索引列・追加名の切断と索引
範囲外 (黙った改名)、実体化済み post での numGlyphs 欄
不整合 (欄を保持しないため証明不能)、loca の値自体
(単調性・glyf 範囲。直接 TTFont)、glyphOrder 重複・
cmap の参照先欠落、必須テーブル内容の構造不正全般の
残り、後方ジャンプ越し保持状態、上界証明不能な動的
添字/点番号、非単点 FDEF ID、CVT 規範の本文明記、
注釈なし素通り (意図的維持)、UNINTEGRATED 3件。失敗は
FAIL 明示・非0終了。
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


def write_bad(td, mutator):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    bad = str(Path(td) / 'bad.ttf')
    Path(bad).write_bytes(mutator(Path(base).read_bytes()))
    return bad


def main() -> int:
    # --- ファイル: maxp.numGlyphs と実態3グリフの不整合 ---
    # 是正前は numGlyphs=2 でグリフ A が黙って消え cmap が
    # 存在しない glyph00002 を指す出力が生成され、0 は
    # 未捕捉 TTLibError となった。
    for value in (0, 1, 2, 4, 99, 65535):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, lambda d, v=value: patch_table(
                d, 'maxp', writes=[(4, '>H', v)]))
            expect_th070(f'ファイル maxp.numGlyphs={value} '
                         '-> open_input TH070',
                         lambda: mp.open_input(bad), 'numGlyphs')
            expect_th070(f'ファイル maxp.numGlyphs={value} '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'numGlyphs')
    # numGlyphs=1 + numberOfHMetrics=1 でも止まる
    # (是正前は H・A が消えた出力が生成された)。
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, lambda d: patch_table(
            patch_table(d, 'maxp', writes=[(4, '>H', 1)]),
            'hhea', writes=[(34, '>H', 1)]))
        expect_th070('ファイル numGlyphs=1+numH=1 '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     'numGlyphs')

    # --- ファイル: post 形式2.0 の numGlyphs 欄不整合・
    #     欄自体の切断 ---
    # 是正前は未捕捉例外かグリフ名の黙った glyphNNNNN 化。
    for value in (0, 1, 2, 4, 99):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, lambda d, v=value: patch_table(
                d, 'post', writes=[(32, '>H', v)]))
            expect_th070(f'ファイル post.numGlyphs={value} '
                         '-> open_input TH070',
                         lambda: mp.open_input(bad), 'post.numGlyphs')
            expect_th070(f'ファイル post.numGlyphs={value} '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post.numGlyphs')
    for new_len in (32, 33):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, lambda d, n=new_len: patch_table(
                d, 'post', new_len=n))
            expect_th070(f'ファイル post形式2.0長{new_len}B '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post')

    # --- ファイル: post 形式4.0 の長さ不整合 ---
    # 是正前は切断で黙った改名、奇数長で未捕捉例外、過長で
    # 余分バイトの黙った破棄となった。
    for new_len in (34, 36, 37, 40, 44):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, lambda d, n=new_len: patch_table(
                d, 'post', new_len=n,
                writes=[(0, '>I', 0x00040000)]))
            expect_th070(f'ファイル post形式4.0長{new_len}B '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'post')

    # --- ファイル: loca 長・indexToLocFormat との不整合 ---
    # 是正前は loca 過長で未捕捉 TTLibError となった
    # (短い形と形式反転は既存 TH070 だった)。
    for new_len in (0, 6, 10, 12, 16):
        with tempfile.TemporaryDirectory() as td:
            bad = write_bad(td, lambda d, n=new_len: patch_table(
                d, 'loca', new_len=n))
            expect_th070(f'ファイル loca長{new_len}B '
                         '-> open_input TH070',
                         lambda: mp.open_input(bad), 'loca')
    with tempfile.TemporaryDirectory() as td:
        bad = write_bad(td, lambda d: patch_table(
            d, 'head', writes=[(50, '>h', 1)]))
        expect_th070('ファイル indexToLocFormat=1 (loca短形式) '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'loca')

    # --- 直接 TTFont: numGlyphs の形不正 ---
    # 是正前は未捕捉例外・壊れた出力・計画素通りだった。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for value in (0, -1, 65536, True, 1.5, '3', None):
            font = TTFont(base, recalcBBoxes=False)
            font['maxp'].numGlyphs = value
            before = set(font.keys())
            try:
                mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
                check(f'maxp.numGlyphs={value!r} '
                      '-> make_plan TH070', False, '(受理された)')
            except mp.ModifyError as e:
                check(f'maxp.numGlyphs={value!r} '
                      '-> make_plan TH070・不変',
                      e.code == mp.TH070
                      and 'maxp.numGlyphs' in e.message
                      and font['maxp'].numGlyphs == value
                      and set(font.keys()) == before,
                      f"({e.code}: {e.message})")
            except Exception as e:
                check(f'maxp.numGlyphs={value!r} '
                      '-> make_plan TH070', False,
                      f'(未捕捉 {type(e).__name__}: {e})')
        font = TTFont(base, recalcBBoxes=False)
        delattr(font['maxp'], 'numGlyphs')
        expect_th070('maxp.numGlyphs属性欠落 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'maxp.numGlyphs')

    # --- 直接 TTFont: numGlyphs と実態の不整合 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for value in (1, 2, 4, 99):
            font = TTFont(base, recalcBBoxes=False)
            font['maxp'].numGlyphs = value
            expect_th070(f'maxp.numGlyphs={value} (実態3) '
                         '-> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'numGlyphs')
    # 他入口でも TH070 (generate_payload は統合工程で
    # getGlyphOrder より前に同じ検査を行う)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for label, fn in (
                ('plan_bases',
                 lambda f: mp.plan_bases(f, mp.ModifyConfig(),
                                         False)),
                ('generate_payload',
                 lambda f: gen.generate_payload(
                     f, mp.ModifyConfig(), gen.Program())),
                ('program_from_source',
                 lambda f: srcmod.program_from_source(
                     f, GLYPH_SRC, mp.ModifyConfig()))):
            font = TTFont(base, recalcBBoxes=False)
            font['maxp'].numGlyphs = 2
            expect_th070(f'maxp.numGlyphs=2 -> {label} TH070',
                         lambda fn=fn, font=font: fn(font),
                         'numGlyphs')
        for value in (0, '3', None):
            font = TTFont(base, recalcBBoxes=False)
            font['maxp'].numGlyphs = value
            expect_th070(
                f'maxp.numGlyphs={value!r} -> generate_payload TH070',
                lambda font=font: gen.generate_payload(
                    font, mp.ModifyConfig(), gen.Program()),
                'maxp.numGlyphs')
        font = TTFont(base, recalcBBoxes=False)
        delattr(font['maxp'], 'numGlyphs')
        expect_th070(
            'maxp.numGlyphs属性欠落 -> generate_payload TH070',
            lambda: gen.generate_payload(
                font, mp.ModifyConfig(), gen.Program()),
            'maxp.numGlyphs')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で
    #     部分変更前に止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['maxp'].numGlyphs = 2
        before = set(font.keys())
        expect_th070('make_plan後 maxp.numGlyphs=2 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'numGlyphs')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = TTFont(base, recalcBBoxes=False)
        font.setGlyphOrder(['.notdef', 'H'])
        expect_th070('make_plan迂回 setGlyphOrder切断 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'numGlyphs')

    # --- グリフ順・loca.locations・glyf 辞書の実態不整合 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        cases = [
            ('setGlyphOrder切断',
             lambda f: f.setGlyphOrder(['.notdef', 'H'])),
            ('setGlyphOrder空',
             lambda f: f.setGlyphOrder([])),
            ('glyphOrder直接切断',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H'])),
            ('glyphOrder過長',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 'A', 'X'])),
            ('glyphOrder文字列',
             lambda f: setattr(f, 'glyphOrder', 'abc')),
            ('glyphOrder非文字列要素',
             lambda f: setattr(f, 'glyphOrder',
                               ['.notdef', 'H', 3])),
            ('loca.locations切断',
             lambda f: setattr(f['loca'], 'locations', [0, 40])),
            ('loca.locations過長',
             lambda f: setattr(f['loca'], 'locations',
                               [0, 40, 66, 92, 92])),
            ('loca.locations属性欠落',
             lambda f: delattr(f['loca'], 'locations')),
            ('loca.locations非列',
             lambda f: setattr(f['loca'], 'locations', 4)),
            ('indexToLocFormat反転 (loca生)',
             lambda f: setattr(f['head'], 'indexToLocFormat', 1)),
        ]
        for label, mut in cases:
            font = TTFont(base, recalcBBoxes=False)
            mut(font)
            expect_th070(f'{label} -> make_plan TH070',
                         lambda font=font: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         'glyphOrder' if '文字列' in label
                         else 'numGlyphs' if 'glyphOrder' in label
                         or 'setGlyphOrder' in label else 'loca')
        # glyf 実体化済みで辞書からグリフが欠けた形。
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        del font['glyf'].glyphs['A']
        expect_th070('glyf辞書からA欠落 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'glyf')
        font = TTFont(base, recalcBBoxes=False)
        font['glyf'].glyphs = []
        expect_th070('glyf.glyphs非辞書 -> make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'glyf')

    # --- 既存受理は従来どおり ---
    # 単独 .notdef フォント (numGlyphs=1 の正常形)。
    with tempfile.TemporaryDirectory() as td:
        one = str(Path(td) / 'one.ttf')
        fullfont.make(one, [], [], lsbs=[])
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(one, out, mp.ModifyConfig(), mp.Payload())
        got = TTFont(out, recalcBBoxes=False)
        check('単独.notdef (numGlyphs=1) -> 受理',
              got.getGlyphOrder() == ['.notdef']
              and got['maxp'].numGlyphs == 1)
    # post 形式1.0・3.0 (32B) と形式4.0 厳密長 (38B) は受理。
    for label, fmt, new_len in (('形式1.0', 0x00010000, 32),
                                ('形式3.0', 0x00030000, 32),
                                ('形式4.0厳密長', 0x00040000, 38)):
        with tempfile.TemporaryDirectory() as td:
            path = write_bad(td, lambda d, f=fmt, n=new_len:
                             patch_table(d, 'post', new_len=n,
                                         writes=[(0, '>I', f)]))
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = TTFont(out, recalcBBoxes=False)
            check(f'post{label} -> 受理',
                  got['maxp'].numGlyphs == 3
                  and len(got.getGlyphOrder()) == 3)
    # グリフ順に無い余分な glyf 辞書項目は compiler93 で
    # TH070 (保存時にグリフが黙って消えるため)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        font['glyf'].glyphs['X'] = font['glyf'].glyphs['H']
        expect_th070('余分なglyf辞書項目 -> TH070 (compiler93)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'glyf.glyphs', "'X'")
    # 正常入力の modify_source は従来どおり。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        got = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> グリフ実態正常',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got['maxp'].numGlyphs == 3
              and len(got['loca'].locations) == 4)

    # --- stub 単体 ---
    def stub_font(**over):
        font = {
            'head': SimpleNamespace(indexToLocFormat=0),
            'maxp': SimpleNamespace(numGlyphs=3),
            'loca': SimpleNamespace(locations=[0, 40, 66, 92]),
        }
        font.update(over)
        return font

    check('stub 正常 (post無し) -> 受理',
          mp._check_num_glyphs(stub_font()) is None)
    check('stub 長形式 locations4件 -> 受理',
          mp._check_num_glyphs(stub_font(
              head=SimpleNamespace(indexToLocFormat=1))) is None)
    for label, font, needle in (
            ('stub maxp欠落',
             {k: v for k, v in stub_font().items()
              if k != 'maxp'}, 'maxp'),
            ('stub loca欠落',
             {k: v for k, v in stub_font().items()
              if k != 'loca'}, 'loca'),
            ('stub head欠落',
             {k: v for k, v in stub_font().items()
              if k != 'head'}, 'head'),
            ('stub numGlyphs=0',
             stub_font(maxp=SimpleNamespace(numGlyphs=0)),
             'maxp.numGlyphs'),
            ('stub numGlyphs=True',
             stub_font(maxp=SimpleNamespace(numGlyphs=True)),
             'maxp.numGlyphs'),
            ('stub locations件数不一致',
             stub_font(loca=SimpleNamespace(
                 locations=[0, 40, 66])), 'loca'),
            ('stub locations欠落',
             stub_font(loca=SimpleNamespace()), 'loca')):
        expect_th070(f'{label} -> TH070',
                     lambda font=font: mp._check_num_glyphs(font),
                     needle)

    # --- lazy 実体化なし・実フォント ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        check('lazy 検査で head・maxp・loca・post・hmtx '
              '実体化なし',
              all(font.tables.get(tag) is None
                  for tag in ('head', 'maxp', 'loca', 'post',
                              'hmtx')))
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} numGlyphs整合検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_num_glyphs(font)
        unmaterialized = all(
            font.tables.get(tag) is None
            for tag in ('head', 'maxp', 'loca', 'post', 'hmtx'))
        num = font['maxp'].numGlyphs
        check(f'{label} numGlyphs整合・実体化なし',
              unmaterialized and num >= 1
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
