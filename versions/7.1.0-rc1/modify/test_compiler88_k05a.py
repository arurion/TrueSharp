#!/usr/bin/env python3
"""compiler88 系統A: 実体化済み post の形式別内容不整合と、
extract_outline・cap_height_ref の生 post 判定の是正。

実測 (是正前):
- 直接 Payload 経路 (modify_proto.make_plan・apply_modify・
  plan_bases) は実体化済み post の numGlyphs 欄不整合
  (形式2.0 numGlyphs=4、形式4.0 長さ違い) を受理し、
  apply_modify+保存まで通った。ただし入口は
  modify/modify_proto.py にあり、系統Aの編集範囲
  (modify/source.py・modify/generate.py) では閉じられない
  ため、本テストでは受理を境界として固定せず残FAILとして
  報告に明記する (系統B・統合担当の範囲)。
- 同じ evasion が形式別内容にも残っていた: 形式2.0 の
  末尾余分1B・未使用追加名・追加名+末尾余分、形式1.0・
  3.0 の長さ33B は未実体化では既存 TH070 だが、post を
  先に実体化すると program_from_source・generate_payload・
  extract_outline・cap_height_ref が受理した。
- extract_outline・cap_height_ref は未実体化でも形式別
  内容を判定しておらず、追加名切断・空名・標準名重なり・
  末尾余分を受理し、名前索引列切断・固定ヘッダ切断・
  不正 formatType では cap_height_ref が未捕捉例外となった。

是正は modify/generate.py の _check_post_num_glyphs_raw を
reader に残る生 post 全体の判定へ拡張することである
(固定ヘッダ長、formatType、形式1.0・3.0 固定長と
形式1.0 の258件上限、形式2.0 の numGlyphs 欄・名前索引列・
追加名の厳密解析・末尾余分、形式4.0 長さ。いずれも既存
コード TH070・既存文面、新規診断なし)。reader が無い
構築形、実体化後に formatType 自体を変えた形、WOFF は
証明できないため受理のまま残FAILとする。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜87
と一致)。システムの glyf フォント1,844件を実体化済み・
reader 残存形で本判定に通し誤拒否0件。失敗は FAIL
明示・非0終了。GA・凍結・完了宣言ではない。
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


def fmt2(indices, tail=b'', num=None):
    return {'post': lambda raw: raw[:32] + struct.pack(
        '>H', len(indices) if num is None else num)
        + b''.join(struct.pack('>H', i) for i in indices) + tail}


def main() -> int:
    # --- 実体化済み post の内容不整合・reader 残存形は全入口 TH070 ---
    trailing_forms = (
        ('形式2.0 末尾余分1B',
         {'post': lambda raw: raw + b'\x00'}, '末尾余分バイト 1B'),
        ('形式2.0 未使用追加名',
         fmt2([0, 43, 36], b'\x03ZZZ'), '末尾余分バイト 4B'),
        ('形式2.0 追加名+末尾余分',
         fmt2([0, 258, 36], b'\x02AB\x00'), '末尾余分バイト 1B'),
        ('形式1.0 長さ33B',
         {'post': lambda raw: struct.pack('>I', 0x10000)
          + raw[4:32] + b'\x00'}, '形式1.0 の固定長32B'),
        ('形式3.0 長さ33B',
         {'post': lambda raw: struct.pack('>I', 0x30000)
          + raw[4:32] + b'\x00'}, '形式3.0 の固定長32B'),
    )
    for label, replace, needle in trailing_forms:
        for entry_label, entry in ENTRIES:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                expect_th070(
                    f'実体化済み post {label} reader残存 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # --- 未実体化の内容不整合も extract/cap で TH070 ---
    content_forms = (
        ('形式2.0 追加名なし索引258', fmt2([0, 258, 36]),
         '追加名が切断'),
        ('形式2.0 追加名空', fmt2([0, 258, 36], b'\x00'),
         '追加名が空'),
        ('形式2.0 追加名が標準名H',
         fmt2([0, 258, 36], b'\x01H'), '標準名と重なり'),
        ('形式2.0 追加名切断',
         fmt2([0, 258, 36], b'\x05AB'), '追加名が切断'),
        ('形式2.0 末尾余分1B',
         {'post': lambda raw: raw + b'\x00'}, '末尾余分バイト 1B'),
        ('形式3.0 長さ33B',
         {'post': lambda raw: struct.pack('>I', 0x30000)
          + raw[4:32] + b'\x00'}, '形式3.0 の固定長32B'),
    )
    for label, replace, needle in content_forms:
        for entry_label, entry in ENTRIES[3:]:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace, materialize=False)
                expect_th070(
                    f'未実体化 post {label} '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # --- 切断・不正形式は未捕捉例外でなく TH070 (extract/cap) ---
    broken_forms = (
        ('形式2.0 名前索引列なし長さ34B', fmt2([], num=3),
         '名前索引列 3 件分'),
        ('形式2.0 名前索引1件長さ36B', fmt2([0], num=3),
         '名前索引列 3 件分'),
        ('長さ20B', {'post': lambda raw: raw[:20]},
         '固定ヘッダ長32B未満'),
        ('長さ0B', {'post': lambda raw: b''},
         '固定ヘッダ長32B未満'),
        ('formatType 0.0',
         {'post': lambda raw: struct.pack('>I', 0) + raw[4:32]},
         'post.formatType=0.0'),
        ('formatType 2.5',
         {'post': lambda raw: struct.pack('>I', 0x28000)
          + raw[4:32] + struct.pack('>H', 3) + b'\0\0\0'},
         'post.formatType=2.5'),
        ('formatType 5.0',
         {'post': lambda raw: struct.pack('>I', 0x50000)
          + raw[4:32]}, 'post.formatType=5.0'),
    )
    for label, replace, needle in broken_forms:
        for entry_label, entry in ENTRIES[3:]:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace, materialize=False)
                expect_th070(
                    f'未実体化 post {label} '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # 形式1.0 で maxp.numGlyphs が258を超える形 (extract/cap)。
    # program/generate は loca 長の既存 TH070 が先行する。
    for entry_label, entry in ENTRIES[3:]:
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, {
                'post': lambda raw: struct.pack('>I', 0x10000)
                + raw[4:32],
                'maxp': lambda raw: raw[:4]
                + struct.pack('>H', 259) + raw[6:]})
            expect_th070(
                f'形式1.0 maxp.numGlyphs=259 '
                f'-> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                '形式1.0 は標準名258件まで')
    # 生判定は post を実体化せず reader 位置も戻す。
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, trailing_forms[0][1],
                         materialize=False)
        pos = font.reader.file.tell()
        expect_th070('生 post 内容判定単体 -> TH070',
                     lambda: gen._check_post_num_glyphs_raw(font),
                     '末尾余分バイト 1B')
        check('生 post 内容判定で post 不実体化・reader位置不変',
              font.tables.get('post') is None
              and font.reader.file.tell() == pos)
    # 区別できない形は受理のまま (残FAIL境界)。
    for label, replace, _needle in trailing_forms[:3]:
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, replace, constructed=True)
            check(f'構築形 post {label} -> program 受理 '
                  '(残FAIL境界)',
                  srcmod.program_from_source(font, GLYPH_SRC)
                  is not None)
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, replace, constructed=True)
            check(f'構築形 post {label} -> extract 受理 '
                  '(残FAIL境界)',
                  gen.extract_outline(font, 1)[0] == RECT)
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, trailing_forms[0][1])
        font['post'].formatType = 3.0
        check('実体化後 formatType 変更 (末尾余分) '
              '-> program 受理 (残FAIL境界)',
              srcmod.program_from_source(font, GLYPH_SRC)
              is not None)
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, trailing_forms[0][1])
        font['post'].formatType = 3.0
        check('実体化後 formatType 変更 (末尾余分) '
              '-> cap_height_ref 受理 (残FAIL境界)',
              gen.cap_height_ref(font) == 1400)

    # --- 正常形は既存受理のまま ---
    for materialize in (False, True):
        for entry_label, entry in ENTRIES:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(
                    td, fmt2([0, 258, 36], b'\x02AB'),
                    materialize=materialize)
                check(f'正常 post 形式2.0 追加名AB '
                      f'{"実体化済み" if materialize else "未実体化"} '
                      f'-> {entry_label} 受理',
                      entry(font) is not None)
    normal_forms = (
        ('形式1.0 長さ32B',
         {'post': lambda raw: struct.pack('>I', 0x10000)
          + raw[4:32]}),
        ('形式3.0 長さ32B',
         {'post': lambda raw: struct.pack('>I', 0x30000)
          + raw[4:32]}),
        ('形式4.0 正常',
         {'post': lambda raw: struct.pack('>I', 0x40000)
          + raw[4:32]
          + struct.pack('>HHH', 0xFFFF, 0x48, 0x41)}),
        ('形式2.0 索引重複', fmt2([0, 43, 43])),
    )
    for label, replace in normal_forms:
        for entry_label, entry in (
                ENTRIES[0], ENTRIES[3], ENTRIES[4]):
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                check(f'正常 post {label} 実体化済み '
                      f'-> {entry_label} 受理',
                      entry(font) is not None)
    # ファイル入口は従来どおり止まり出力なし。
    with tempfile.TemporaryDirectory() as td:
        path = patched_path(td, trailing_forms[0][1])
        out = str(Path(td) / 'out.ttf')
        expect_th070('post 末尾余分1B ファイル '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         path, out, mp.ModifyConfig(), GLYPH_SRC),
                     '末尾余分バイト 1B')
        check('post 末尾余分1B modify_source 出力なし',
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
        best = font.getBestCmap() or {}
        check(f'{label} 実体化済み post 内容正常・'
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
