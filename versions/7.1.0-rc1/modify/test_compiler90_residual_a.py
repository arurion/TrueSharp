#!/usr/bin/env python3
"""compiler90 系統A: 構築形・formatType変更形の実体化済み
post 欄・内容不整合の是正。

compiler89 は reader に残る生 post の不整合を全入口で止めた
が、reader が無い構築形と実体化後に formatType 自体を変えた
形は残FAILだった。実測 (是正前、3グリフ合成フォント):
形式1.0 でグリフ順が標準名列でない形は保存・再読込で全
グリフ名が標準名へ化け、形式4.0 で文字コードへ往復できない
名 (foo・uni0048・単独の H#1 等) は glyphNNNNN・H 等へ
化け、uniZZZZ は保存時に未捕捉 ValueError となった。
形式2.0 の末尾未使用追加名は保存した出力自体が末尾余分
バイトで再入力 TH070 になる壊れた出力となり、mapping の
キー不在は黙って破棄され、PostScript 名重複が #連番形で
ない形は再読込で黙って改名され、名前索引が65,535を超える
形は保存時に未捕捉 OverflowError となった。いずれも
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source を素通りしていた。

是正は _check_post_content の実体化済み判定へ、宣言形式で
グリフ名を表せることの整合 (形式1.0 標準名列、形式4.0
文字コード往復、形式2.0 の mapping キー・PostScript 名
重複・末尾追加名・名前索引上限) を既存コード TH070
(新規診断なし) で加えることである。形式3.0 の内部名
(再導出名と食い違う形は compiler94 で TH070 へ追随。
本スイートの形式3.0 正常形は H/A 一致のため受理のまま)、
mapping 付け替え自体、末尾でない未使用追加名・重複
追加名、重複名の #連番形、gid0 の .notdef (形式4.0) は
既存受理として維持する。生 post の情報が落ちた構築形と
再導出名と一致する内部名の形式3.0 への変更形は区別
できないため残FAILとして維持する (compiler89 の境界
テストが固定)。正常入力の生成
バイトは不変 (合成入力 673015a6643118e7…、DejaVuSans
Modify Align a44655de8212… は compiler83〜89 と一致)。
システムの glyf フォント1,844件を実体化済み post で本判定
に通し誤拒否0件 (報告参照)。失敗は FAIL 明示・非0終了。
GA・凍結・完了宣言ではない。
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
    except gen.GenerateError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def rename(font, old, new):
    font.glyphOrder = [new if n == old else n
                       for n in font.glyphOrder]
    if hasattr(font, '_reverseGlyphOrderDict'):
        del font._reverseGlyphOrderDict
    glyf = font['glyf']
    glyf.glyphs[new] = glyf.glyphs.pop(old)
    if hasattr(glyf, 'glyphOrder'):
        glyf.glyphOrder = list(font.glyphOrder)
    hmtx = font['hmtx']
    hmtx.metrics[new] = hmtx.metrics.pop(old)
    for sub in font['cmap'].tables:
        for cp, name in list(sub.cmap.items()):
            if name == old:
                sub.cmap[cp] = new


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

    def set_fmt(value):
        return lambda f: setattr(f['post'], 'formatType', value)

    def rename_fmt(old, new, value):
        def mutate(f):
            rename(f, old, new)
            f['post'].formatType = value
        return mutate

    def overflow(f):
        rename(f, 'A', 'H2')
        f['post'].extraNames = [f'x{i}' for i in range(65278)] \
            + ['H2']

    # --- 構築形の不整合は直接全入口で TH070 ---
    bad_forms = (
        ('形式1.0 順が標準名列でない', set_fmt(1.0), '形式1.0'),
        ('形式4.0 名 foo', rename_fmt('H', 'foo', 4.0), '形式4.0'),
        ('形式4.0 名 uniZZZZ', rename_fmt('H', 'uniZZZZ', 4.0),
         'uniXXXX'),
        ('形式4.0 名 uni0048', rename_fmt('H', 'uni0048', 4.0),
         '形式4.0'),
        ('形式4.0 単独 H#1', rename_fmt('H', 'H#1', 4.0),
         '形式4.0'),
        ('形式2.0 末尾未使用追加名',
         lambda f: setattr(f['post'], 'extraNames', ['ZZZ']),
         '末尾の追加名'),
        ('形式2.0 mappingキー不在',
         lambda f: setattr(f['post'], 'mapping',
                           {'ZZZ': 'YYY'}),
         'post.mapping'),
        ('形式2.0 mapping他グリフ名へ衝突',
         lambda f: setattr(f['post'], 'mapping', {'H': 'A'}),
         'PostScript 名'),
        ('形式2.0 mapping同名へ寄せ',
         lambda f: setattr(f['post'], 'mapping',
                           {'H': 'ZZZ', 'A': 'ZZZ'}),
         'PostScript 名'),
        ('形式2.0 名前索引溢れ', overflow, '65535'),
    )
    for label, mutate, needle in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'構築形 post {label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[5][1])
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('構築形 post 末尾未使用追加名 '
                     '-> apply_modify TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     '末尾の追加名')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order)
    # reader が残る形式変更形も同一境界 (生判定の早期復帰を
    # 実体化済み整合が補う)。
    for label, mutate, needle in bad_forms[:5]:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate, constructed=False)
            expect_th070(
                f'形式変更形 post {label} reader残存 '
                '-> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needle in (bad_forms[0], bad_forms[2],
                                      bad_forms[5]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'構築形 post {label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def fmt1_standard(f):
        rename(f, 'H', '.null')
        rename(f, 'A', 'nonmarkingreturn')
        f['post'].formatType = 1.0

    def extra_before_used(f):
        rename(f, 'H', 'AB')
        f['post'].extraNames = ['ZZZ', 'AB']

    def extra_dup_used(f):
        rename(f, 'H', 'AB')
        f['post'].extraNames = ['AB', 'AB']

    def mapping_dup_legit(f):
        rename(f, 'A', 'H#1')
        f['post'].mapping = {'H#1': 'H'}

    def mapping_rename_extra(f):
        rename(f, 'H', 'AB')
        f['post'].extraNames = ['AB']
        f['post'].mapping = {'AB': 'ZZZ'}

    normal_forms = (
        ('形式2.0 正常', lambda f: None),
        ('形式1.0 標準名列', fmt1_standard),
        ('形式3.0 内部名', set_fmt(3.0)),
        ('形式4.0 .notdef・H・A', set_fmt(4.0)),
        ('形式4.0 glyph00000',
         rename_fmt('.notdef', 'glyph00000', 4.0)),
        ('形式4.0 glyph00001',
         rename_fmt('H', 'glyph00001', 4.0)),
        ('形式4.0 H・H#1', rename_fmt('A', 'H#1', 4.0)),
        ('形式4.0 uni0000', rename_fmt('H', 'uni0000', 4.0)),
        ('形式2.0 mapping付け替え',
         lambda f: setattr(f['post'], 'mapping', {'H': 'ZZZ'})),
        ('形式2.0 mapping重複#連番形', mapping_dup_legit),
        ('形式2.0 未使用追加名が末尾でない', extra_before_used),
        ('形式2.0 重複追加名', extra_dup_used),
        ('形式2.0 付け替えで追加名が後ろへ付く',
         mapping_rename_extra),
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
                check(f'正常 post {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # stub (グリフ順が証明できない形) は判定しない。
    check('stub 形式2.0 -> 受理',
          mp._check_post_content(
              {'post': SimpleNamespace(
                  formatType=2.0, extraNames=['foo'],
                  mapping={})}) is None)
    check('stub 形式4.0 -> 受理',
          mp._check_post_content(
              {'post': SimpleNamespace(formatType=4.0)}) is None)

    # --- ファイル入口の正常形式1.0・4.0 は従来どおり受理 ---
    for label, replace in (
            ('形式1.0', {'post': lambda raw:
                         struct.pack('>I', 0x10000) + raw[4:32]}),
            ('形式4.0', {'post': lambda raw:
                         struct.pack('>I', 0x40000) + raw[4:32]
                         + struct.pack('>HHH', 0xFFFF, 0x48,
                                       0x41)})):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            path = str(Path(td) / 'in.ttf')
            Path(path).write_bytes(rebuild_sfnt(
                Path(base).read_bytes(), replace))
            out = str(Path(td) / 'out.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            got = TTFont(out, recalcBBoxes=False)
            check(f'ファイル post {label} 正常形 '
                  '-> modify_file 受理・形式保持',
                  Path(out).is_file()
                  and got['post'].formatType
                  == float(label[2:5]))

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
        _order = font.getGlyphOrder()
        mp._check_post_content(font)
        check(f'{label} 実体化済み post 本判定・plan_bases 受理',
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
