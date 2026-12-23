#!/usr/bin/env python3
"""compiler87 系統A: 実体化済み post の numGlyphs 欄不整合と、
グリフ順が証明できない実体化済み形の輪郭数の是正。

実測 (是正前):
- post 形式2.0 の numGlyphs が大きい側 (4・99) と形式4.0 の
  長さ違い (索引2件・4件) は、post を先に実体化すると
  program_from_source・generate_payload・extract_outline・
  cap_height_ref が受理していた (未実体化では既存 TH070)。
  実体化で欄情報は落ちるが、reader が残る形では生 post の
  宣言長・先頭34Bが読めるため、実体化の有無で結果が変わる
  形として区別できる。
- post 形式3.0 で font/glyf のグリフ順を消し
  post.glyphOrder=None (形式3.0 の正常な一時状態) とした
  順未証明形では、輪郭数-2の H で program_from_source が
  未捕捉 NotImplementedError、-3の A・属性だけ-2の H では
  受理となり、extract_outline・cap_height_ref も未捕捉
  例外だった (generate_payload は計画段の再判定で TH070)。

是正は modify/source.py・modify/generate.py の入口で、
reader に残る生 post の numGlyphs 宣言 (形式2.0 の欄・
切断、形式4.0 の長さ) を maxp.numGlyphs と照合し、
導出後のグリフ順で全グリフの輪郭数-2以下・辞書欠落を
判定することである。いずれも既存コード TH070 (新規診断
なし)。extract_outline・cap_height_ref は対象グリフだけを
判定する。reader が無い構築形、実体化後に formatType
自体を変えた形は正常形・形式変換の編集と区別できない
ため受理のまま残FAILとする。空・輪郭数0・単純・複合
(-1)、正常入力の生成バイトは不変 (余分な glyf 辞書
項目は当時既存受理だったが compiler93 で TH070 と
なり、下の期待も追随した。
合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜86 と一致)。直接 Payload
経路 (make_plan 等) は modify_proto 系の範囲であり本弾
では触れていない。失敗は FAIL 明示・非0終了。GA・凍結・
完了宣言ではない。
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

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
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


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT), ('A', 0x41, RECT)],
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


def rebuild_sfnt(data: bytes, replace) -> bytes:
    num_tables = struct.unpack('>H', data[4:6])[0]
    order, tables = [], {}
    for i in range(num_tables):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode('latin-1')
        _cs, offset, length = struct.unpack(
            '>III', data[entry + 4:entry + 16])
        order.append(tag)
        tables[tag] = bytearray(data[offset:offset + length])
    for tag, fn in replace.items():
        tables[tag] = bytearray(fn(bytes(tables[tag])))
    out = bytearray(data[:12]) + bytearray(16 * num_tables)
    offsets = {}
    for tag in order:
        while len(out) % 4:
            out += b'\0'
        offsets[tag] = len(out)
        out += tables[tag]
    for i, tag in enumerate(order):
        entry = 12 + 16 * i
        out[entry:entry + 4] = tag.encode('latin-1')
        checksum = mp._table_checksum(
            bytes(out), tag, offsets[tag], len(tables[tag]))
        struct.pack_into('>III', out, entry + 4, checksum,
                         offsets[tag], len(tables[tag]))
    return bytes(out)


def patched_path(td, replace):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    path = str(Path(td) / 'in.ttf')
    Path(path).write_bytes(
        rebuild_sfnt(Path(base).read_bytes(), replace))
    return path


def geo(font):
    return gen.generate_payload(
        font, mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(
            unicode_cp=0x41, ops=list(OPS))]))


ENTRIES = (
    ('program_from_source',
     lambda font: srcmod.program_from_source(font, GLYPH_SRC)),
    ('generate_payload 空',
     lambda font: gen.generate_payload(
         font, mp.ModifyConfig(), gen.Program())),
    ('generate_payload 幾何ops', geo),
    ('extract_outline', lambda font: gen.extract_outline(font, 1)),
    ('cap_height_ref', lambda font: gen.cap_height_ref(font)),
)


def post_font(td, replace, materialize=True, constructed=False):
    font = TTFont(patched_path(td, replace), recalcBBoxes=False)
    if constructed:
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        font.reader = None
    elif materialize:
        _post = font['post']
    return font


def post3_font(td, mutate=None, glyf_order='delete'):
    """形式3.0・順未証明形 (post.glyphOrder=None が正常状態)。"""
    font = TTFont(
        patched_path(td, {'post': lambda raw:
                          struct.pack('>I', 0x30000) + raw[4:32]}),
        recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    if mutate is not None:
        mutate(font)
    if hasattr(font, 'glyphOrder'):
        del font.glyphOrder
    if glyf_order == 'delete':
        if hasattr(font['glyf'], 'glyphOrder'):
            del font['glyf'].glyphOrder
    else:
        font['glyf'].glyphOrder = glyf_order
    font['post'].glyphOrder = None
    return font


def set_contours(target, mode, nc):
    def mutate(font):
        glyph = font['glyf'].glyphs[target]
        if mode == 'expand':
            glyph.expand(font['glyf'])
            glyph.numberOfContours = nc
        elif mode == 'data':
            glyph.data = struct.pack('>h', nc) + glyph.data[2:]
        else:
            glyph.numberOfContours = nc
    return mutate


def main() -> int:
    # --- 実体化済み post・reader 残存形は全入口 TH070 ---
    post_forms = (
        ('形式2.0 numGlyphs=4',
         {'post': lambda raw: raw[:32] + struct.pack('>H', 4)
          + b''.join(struct.pack('>H', i)
                     for i in [0, 43, 36, 37])},
         'post.numGlyphs=4'),
        ('形式2.0 numGlyphs=99',
         {'post': lambda raw: raw[:32] + struct.pack('>H', 99)
          + b''.join(struct.pack('>H', i)
                     for i in [0, 43, 36] + [37] * 96)},
         'post.numGlyphs=99'),
        ('形式4.0 索引2件',
         {'post': lambda raw: struct.pack('>I', 0x00040000)
          + raw[4:32] + struct.pack('>HH', 0xFFFF, 0x48)},
         '形式4.0'),
        ('形式4.0 索引4件',
         {'post': lambda raw: struct.pack('>I', 0x00040000)
          + raw[4:32]
          + struct.pack('>HHHH', 0xFFFF, 0x48, 0x41, 0x42)},
         '形式4.0'),
    )
    for label, replace, needle in post_forms:
        for entry_label, entry in ENTRIES:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                expect_th070(
                    f'実体化済み post {label} reader残存 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle, 'maxp.numGlyphs=3')
    # 小さい側は抽出・CapHeight でも生欄で止める
    # (program/generate は既存 post.mapping 判定が先)。
    for entry_label, entry in ENTRIES[3:]:
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, {'post': lambda raw:
                                  raw[:32]
                                  + struct.pack('>HHH', 2, 0, 43)})
            expect_th070(
                f'実体化済み post 形式2.0 numGlyphs=2 '
                f'-> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'post.numGlyphs=2')
    # numGlyphs 欄自体の切断は実体化できず、抽出・
    # CapHeight の未捕捉例外だった形も TH070 とする。
    for length in (32, 33):
        for entry_label, entry in ENTRIES[3:]:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(
                    td, {'post': lambda raw, length=length:
                         raw[:length]}, materialize=False)
                expect_th070(
                    f'post 形式2.0 長さ{length}B 欄切断 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'numGlyphs 欄が切断')
    # 生判定は post を実体化せず reader 位置も戻す。
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, post_forms[0][1], materialize=False)
        pos = font.reader.file.tell()
        expect_th070('生 post 判定単体 -> TH070',
                     lambda: gen._check_post_num_glyphs_raw(font),
                     'post.numGlyphs=4')
        check('生 post 判定で post 不実体化・reader位置不変',
              font.tables.get('post') is None
              and font.reader.file.tell() == pos)
    # 区別できない形は受理のまま (残FAIL境界)。
    for label, replace in (post_forms[0][:2], post_forms[2][:2]):
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, replace, constructed=True)
            check(f'構築形 post {label} -> program 受理 '
                  '(残FAIL境界)',
                  srcmod.program_from_source(font, GLYPH_SRC)
                  is not None)
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, replace, constructed=True)
            check(f'構築形 post {label} -> generate 幾何ops '
                  '受理 (残FAIL境界)', geo(font) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, post_forms[0][1])
        font['post'].formatType = 3.0
        check('実体化後 formatType 変更 -> program 受理 '
              '(残FAIL境界)',
              srcmod.program_from_source(font, GLYPH_SRC)
              is not None)
    # 正常な実体化済み post は既存受理のまま。
    for label, replace in (
            ('形式2.0 正常', {}),
            ('形式4.0 正常',
             {'post': lambda raw: struct.pack('>I', 0x00040000)
              + raw[4:32]
              + struct.pack('>HHH', 0xFFFF, 0x48, 0x41)})):
        for entry_label, entry in ENTRIES:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                check(f'実体化済み post {label} '
                      f'-> {entry_label} 受理',
                      entry(font) is not None)

    # --- 順未証明形の輪郭数-2以下は導出後順で TH070 ---
    for entry_label, entry in ENTRIES:
        with tempfile.TemporaryDirectory() as td:
            font = post3_font(
                td, set_contours('H', 'expand', -2))
            expect_th070(
                f'順未証明 H 輪郭数-2 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H'", '輪郭数 -2', '-2以下')
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td, set_contours('H', 'expand', -2))
        expect_th070('順未証明 H 輪郭数-2 空ソース -> TH070',
                     lambda: srcmod.program_from_source(font, ''),
                     '輪郭数 -2')
    for glyf_order in (['.notdef', 'H'],
                       ['.notdef', 'H', 'ZZZ'],
                       ['.notdef', 'ZZZ', 'A']):
        with tempfile.TemporaryDirectory() as td:
            font = post3_font(
                td, set_contours('H', 'expand', -2),
                glyf_order=glyf_order)
            expect_th070(
                f'順未証明 glyf.glyphOrder={glyf_order} '
                'H 輪郭数-2 -> program TH070',
                lambda font=font:
                srcmod.program_from_source(font, GLYPH_SRC),
                '輪郭数 -2')
    # 非対象グリフでも生成・ソース入口は全グリフ判定する。
    for entry_label, entry in (
            ('program 空ソース',
             lambda font: srcmod.program_from_source(font, '')),
            ('program 宣言あり',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC)),
            ('generate 幾何ops', geo)):
        with tempfile.TemporaryDirectory() as td:
            font = post3_font(
                td, set_contours('A', 'expand', -3))
            expect_th070(
                f'順未証明 A 輪郭数-3 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'A'", '輪郭数 -3')
    # 抽出・CapHeight は対象だけ判定する既存境界。
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td, set_contours('A', 'expand', -3))
        check('順未証明 A 輪郭数-3 -> extract H 受理 '
              '(対象限定)', gen.extract_outline(font, 1)[0]
              == RECT)
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td, set_contours('A', 'expand', -3))
        check('順未証明 A 輪郭数-3 -> cap_height_ref 受理 '
              '(対象限定)', gen.cap_height_ref(font) == 1400)
    for mode in ('data', 'attr'):
        for entry_label, entry in (
                ('program', ENTRIES[0][1]),
                ('extract', ENTRIES[3][1]),
                ('cap', ENTRIES[4][1])):
            with tempfile.TemporaryDirectory() as td:
                font = post3_font(
                    td, set_contours('H', mode, -2))
                expect_th070(
                    f'順未証明 H {mode} 輪郭数-2 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    '輪郭数 -2')
    # 導出順のグリフ欠落 (余分項目で件数を合わせた形)。
    def drop_h(font):
        del font['glyf'].glyphs['H']
        font['glyf'].glyphs['extra'] = SimpleNamespace(
            numberOfContours=1)
    for entry_label, entry in ENTRIES:
        with tempfile.TemporaryDirectory() as td:
            font = post3_font(td, drop_h)
            expect_th070(
                f'順未証明 H 欠落+余分項目 '
                f'-> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                "グリフ 'H' がなく")
    # 余分項目の-2 は compiler93 で TH070、正常な順未証明形は受理。
    def add_extra(font):
        font['glyf'].glyphs['extra'] = SimpleNamespace(
            numberOfContours=-2)
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td, add_extra)
        expect_th070('順未証明 余分項目 輪郭数-2 -> program '
                     'TH070 (compiler93)',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     'glyf.glyphs', "'extra'")
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td, add_extra)
        expect_th070('順未証明 余分項目 輪郭数-2 -> generate '
                     'TH070 (compiler93)',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     'glyf.glyphs', "'extra'")
    for entry_label, entry in ENTRIES:
        with tempfile.TemporaryDirectory() as td:
            font = post3_font(td)
            check(f'順未証明 正常 -> {entry_label} 受理',
                  entry(font) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = post3_font(td)
        check('順未証明 正常 cap_height_ref は H の ymax',
              gen.cap_height_ref(font) == 1400)

    # ファイル入口は従来どおり生判定で止まり出力なし。
    with tempfile.TemporaryDirectory() as td:
        path = patched_path(td, post_forms[0][1])
        out = str(Path(td) / 'out.ttf')
        expect_th070('post numGlyphs=4 ファイル '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         path, out, mp.ModifyConfig(), GLYPH_SRC),
                     'post.numGlyphs=4')
        check('post numGlyphs=4 modify_source 出力なし',
              not Path(out).exists())
    # WOFF は reader の生バイトが圧縮形のため生判定せず、
    # 抽出・CapHeight の既存受理を維持する。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        font.flavor = 'woff'
        woff = str(Path(td) / 'in.woff')
        font.save(woff)
        loaded = TTFont(woff, recalcBBoxes=False)
        _post = loaded['post']
        check('WOFF 実体化済み post -> extract 受理',
              gen.extract_outline(loaded, 1)[0] == RECT)
        check('WOFF 実体化済み post -> cap_height_ref 受理',
              gen.cap_height_ref(loaded) == 1400)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _post = font['post']    # 実体化済み・reader残存形
        gen._check_post_num_glyphs_raw(font)
        gen._check_derived_glyph_contours(font)
        best = font.getBestCmap() or {}
        check(f'{label} 実体化済み post・輪郭数正常・'
              'cap_height_ref 受理',
              0x48 in best and gen.cap_height_ref(font) > 0,
              f"(numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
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
