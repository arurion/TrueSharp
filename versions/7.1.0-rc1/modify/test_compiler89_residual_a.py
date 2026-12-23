#!/usr/bin/env python3
"""compiler89 系統A: 直接 Payload 経路の実体化済み post 欄・
形式別内容不整合の是正。

実測 (是正前): 3グリフ合成フォントで post 実体化済み・
reader 残存形の形式2.0 numGlyphs=4、形式2.0 末尾余分1B・
未使用追加名、形式1.0・3.0 長さ33B、形式4.0 長さ違いは、
未実体化では既存 TH070 だが plan_bases・make_plan・
apply_modify (make_plan 迂回) を全て受理し、保存まで通って
グリフ順3件のまま黙って正規化された (compiler88 残FAIL)。
compiler87・88 のソース・生成経路の生 post 判定
(generate._check_post_num_glyphs_raw) は直接 Payload 経路を
通らなかった。

是正は判定本体を modify_proto._check_post_raw_reader へ移し、
open_input・plan_bases・make_plan・apply_modify の部分変更前
に呼び、generate 側は委譲して同一境界を保つことである
(固定ヘッダ長、formatType、形式1.0・3.0 固定長と形式1.0 の
258件上限、形式2.0 の numGlyphs 欄・名前索引列・追加名の
厳密解析・末尾余分、形式4.0 長さ。いずれも既存コード
TH070・既存文面、新規診断なし)。reader が無い構築形、
実体化後に formatType 自体を変えた形、WOFF は証明できない
ため受理のまま残FAILとする。正常入力の生成バイトは不変
(合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜88 と一致)。システムの glyf
フォント1,844件を実体化済み・reader 残存形で本判定に通し
誤拒否0件 (報告参照)。失敗は FAIL 明示・非0終了。
GA・凍結・完了宣言ではない。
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
    # apply_modify 迂回用の正常 Plan (壊れた形でも部分変更前に
    # 止まることを見る)。
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(post_font(td, {}), mp.ModifyConfig(),
                            mp.Payload())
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
    # --- 実体化済み post の欄・内容不整合・reader 残存形は
    # 直接 Payload 全入口で TH070 (是正前は全て受理・保存可) ---
    bad_forms = (
        ('形式2.0 numGlyphs=4', fmt2([0, 43, 36, 36], num=4),
         'post.numGlyphs=4'),
        ('形式2.0 numGlyphs=99',
         fmt2([0, 43, 36] + [36] * 96, num=99),
         'post.numGlyphs=99'),
        ('形式2.0 末尾余分1B',
         {'post': lambda raw: raw + b'\x00'}, '末尾余分バイト 1B'),
        ('形式2.0 未使用追加名',
         fmt2([0, 43, 36], b'\x03ZZZ'), '末尾余分バイト 4B'),
        ('形式1.0 長さ33B',
         {'post': lambda raw: struct.pack('>I', 0x10000)
          + raw[4:32] + b'\x00'}, '形式1.0 の固定長32B'),
        ('形式3.0 長さ33B',
         {'post': lambda raw: struct.pack('>I', 0x30000)
          + raw[4:32] + b'\x00'}, '形式3.0 の固定長32B'),
        ('形式4.0 長さ4件分',
         {'post': lambda raw: struct.pack('>I', 0x40000)
          + raw[4:32] + struct.pack('>4H', 0, 1, 2, 3)},
         '形式4.0'),
        ('形式4.0 長さ2件分',
         {'post': lambda raw: struct.pack('>I', 0x40000)
          + raw[4:32] + struct.pack('>2H', 0, 1)},
         '形式4.0'),
    )
    for label, replace, needle in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                expect_th070(
                    f'実体化済み post {label} reader残存 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # apply_modify は部分変更前に止まり、テーブル集合・
    # グリフ順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, bad_forms[0][1])
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('実体化済み post numGlyphs=4 '
                     '-> apply_modify TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'post.numGlyphs=4')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order)
    # 未実体化でも直接入口は従来どおり TH070 (対照)。
    for label, replace, needle in bad_forms:
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, replace, materialize=False)
            expect_th070(
                f'未実体化 post {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    # ソース・生成経路も同一境界のまま (委譲後も TH070)。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, bad_forms[0][1])
            expect_th070(
                f'実体化済み post numGlyphs=4 reader残存 '
                f'-> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'post.numGlyphs=4')
    # 生判定は post を実体化せず reader 位置も戻す。
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, bad_forms[2][1], materialize=False)
        pos = font.reader.file.tell()
        expect_th070('生 post 判定単体 -> TH070',
                     lambda: mp._check_post_raw_reader(font),
                     '末尾余分バイト 1B')
        check('生 post 判定で post 不実体化・reader位置不変',
              font.tables.get('post') is None
              and font.reader.file.tell() == pos)
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, {})
        pos = font.reader.file.tell()
        mp._check_post_raw_reader(font)
        check('正常 post 生判定で reader位置不変',
              font.reader.file.tell() == pos)

    # --- 区別できない形は受理のまま (残FAIL境界) ---
    for label, replace in (('末尾余分1B', bad_forms[2][1]),
                           ('numGlyphs=4', bad_forms[0][1])):
        for entry_label, entry in direct_entries[:2]:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace, constructed=True)
                check(f'構築形 post {label} -> {entry_label} 受理 '
                      '(残FAIL境界)',
                      entry(font) is not None)
    for entry_label, entry in direct_entries[:2]:
        with tempfile.TemporaryDirectory() as td:
            font = post_font(td, bad_forms[2][1])
            font['post'].formatType = 3.0
            check(f'実体化後 formatType 変更 (末尾余分) '
                  f'-> {entry_label} 受理 (残FAIL境界)',
                  entry(font) is not None)
    # WOFF は reader の生バイトが圧縮形のため生判定せず、
    # 抽出の既存受理を維持する (直接入口は従来から loca 生
    # 判定等で TH070 であり、本判定の対象ではない)。
    with tempfile.TemporaryDirectory() as td:
        font = post_font(td, bad_forms[2][1])
        _order = font.getGlyphOrder()
        font.flavor = 'woff'
        woff = str(Path(td) / 'in.woff')
        font.save(woff)
        loaded = TTFont(woff, recalcBBoxes=False)
        _post = loaded['post']
        mp._check_post_raw_reader(loaded)    # 例外なしが受理
        check('WOFF 実体化済み post (末尾余分由来) '
              '-> 生判定単体・extract 受理 (残FAIL境界)',
              gen.extract_outline(loaded, 1)[0] == RECT)

    # --- 正常形は既存受理のまま (直接全入口) ---
    normal_forms = (
        ('形式2.0 正常', {}),
        ('形式2.0 追加名AB', fmt2([0, 258, 36], b'\x02AB')),
        ('形式2.0 索引重複', fmt2([0, 43, 43])),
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
    )
    for label, replace in normal_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = post_font(td, replace)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常 post {label} 実体化済み '
                      f'-> {entry_label} 受理', accepted)
    # ファイル入口は従来どおり止まり出力なし。
    with tempfile.TemporaryDirectory() as td:
        path = patched_path(td, bad_forms[2][1])
        out = str(Path(td) / 'out.ttf')
        expect_th070('post 末尾余分1B ファイル '
                     '-> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     '末尾余分バイト 1B')
        check('post 末尾余分1B modify_file 出力なし',
              not Path(out).exists())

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
        mp._check_post_raw_reader(font)
        check(f'{label} 実体化済み post 生判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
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
