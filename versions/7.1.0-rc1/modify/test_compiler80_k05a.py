#!/usr/bin/env python3
"""compiler80 系統A: 残FAIL縮小。

cmap の参照先欠落。compiler79 は逆引きキャッシュの陳腐化を
閉じたが、cmap 自体の参照先は残FAILだった。実測 (是正前):
生形式12で gid=99・3 (numGlyphs=3) を指すファイルは全入口
を素通りし、出力で U+0041 が存在しない glyph00099・
glyph00003 を指した。形式0・2・4 (idDelta・
glyphIndexArray)・6・13・14 (non-default UVS) の範囲外
gid も glyphNNNNN 名として黙って出力され、形式12の
グループ末尾だけ範囲外の形、形式4の最終セグメント以外・
重なるセグメント・切断・記録 offset 範囲外・形式8/10/
未知形式は黙った対応消失か未捕捉例外となった。直接
TTFont の実体化済み辞書で参照先名が無い・空・非文字列の
形は保存時に未捕捉 KeyError、キー形不正は未捕捉例外、
bool/float キーは黙って別コードへ化け、形式12の
U+110000 キーは不正なコードのまま出力された。
cmap.tables・サブテーブル欄・形式とクラスの不一致・
data と辞書の併存・形式違いの辞書共有も未捕捉例外か
黙った消失・化けとなった。

是正は、生 cmap (lazy・未展開サブテーブル・DefaultTable
生バイト列) では形式0・2・4・6・12・13・14 の全参照 gid
が 0 か numGlyphs 未満であることと参照先を特定する構造
が読めること、実体化済み辞書ではキーが形式容量内の整数
で参照先名がグリフ順にあること (形式14は uvsDict) を
TH070 で止めることである。判定は _check_glyph_order 内で
全入口 (open_input・make_plan・apply_modify・plan_bases・
generate_payload・program_from_source) 共通に行い、
make_plan 後破壊・make_plan 迂回でも部分変更前に止める。
lazy 入力は cmap・post を実体化しない。gid=0・.notdef
対応、空 cmap・空辞書、重複記録・同一形式の辞書共有、
形式6末尾余分、reserved 等の参照先と無関係な欄、
サロゲート範囲コードは既存受理として維持する
(cmap 版数非0は compiler180 F7 で TH070 化)。正常入力の生成
バイトは不変である。

残FAIL: loca の値自体、実体化済み post での numGlyphs 欄
不整合 (欄を保持しないため証明不能)、glyf テーブル側
glyphOrder 属性の陳腐化、Unicode cmap を持たない形・
サロゲート範囲コード・cmap 版数/reserved/searchRange 等
の参照先と無関係な欄、必須テーブル内容の構造不正全般の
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
from fontTools.ttLib.tables._c_m_a_p import (  # noqa: E402
    CmapSubtable, table__c_m_a_p)
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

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


def patch_table(data: bytes, tag: str, new_len=None,
                writes=()) -> bytes:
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


def write_patched(td, mutator):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    bad = str(Path(td) / 'bad.ttf')
    Path(bad).write_bytes(mutator(Path(base).read_bytes()))
    return bad


# --- cmap チャンク構築 (生形式の実測用) ---

def cmap_bytes(subs):
    out = struct.pack('>HH', 0, len(subs))
    offset = 4 + 8 * len(subs)
    body = b''
    for platform, encoding, chunk in subs:
        out += struct.pack('>HHI', platform, encoding,
                           offset + len(body))
        body += chunk
    return out + body


def fmt0(gid):
    array = bytearray(256)
    array[0x41] = gid
    return struct.pack('>HHH', 0, 262, 0) + bytes(array)


def fmt2(gid):
    return (struct.pack('>HHH', 2, 6 + 512 + 8 + 2, 0)
            + b'\x00\x00' * 256
            + struct.pack('>HHhH', 0x41, 1, 0, 2)
            + struct.pack('>H', gid))


def fmt4_delta(segments):
    # segments: [(start, end, delta)] (最終セグメント含む)
    seg = len(segments)
    length = 16 + 8 * seg
    return (struct.pack('>HHHHHHH', 4, length, 0, 2 * seg,
                        0, 0, 0)
            + struct.pack(f'>{seg}H',
                          *[end for _s, end, _d in segments])
            + struct.pack('>H', 0)
            + struct.pack(f'>{seg}H',
                          *[start for start, _e, _d in segments])
            + struct.pack(f'>{seg}h',
                          *[delta for _s, _e, delta in segments])
            + struct.pack(f'>{seg}H', *([0] * seg)))


def fmt4_array(gid, range_offset=6):
    return (struct.pack('>HHHHHHH', 4, 44, 0, 6, 0, 0, 0)
            + struct.pack('>3H', 0x41, 0x48, 0xFFFF)
            + struct.pack('>H', 0)
            + struct.pack('>3H', 0x41, 0x48, 0xFFFF)
            + struct.pack('>3h', 0, 0, 1)
            + struct.pack('>3H', range_offset, 6, 0)
            + struct.pack('>2H', gid, 1))


def fmt6(gid, extra=b''):
    return (struct.pack('>HHHHH', 6, 12 + len(extra), 0, 0x41, 1)
            + struct.pack('>H', gid) + extra)


def fmt8(gid):
    return (struct.pack('>HHII', 8, 0, 8208 + 12, 0)
            + bytes(8192) + struct.pack('>I', 1)
            + struct.pack('>III', 0x41, 0x41, gid))


def fmt10(gid):
    return (struct.pack('>HHII', 10, 0, 22, 0)
            + struct.pack('>II', 0x41, 1)
            + struct.pack('>H', gid))


def fmt12(groups):
    return (struct.pack('>HHIII', 12, 0, 16 + 12 * len(groups),
                        0, len(groups))
            + b''.join(struct.pack('>III', *group)
                       for group in groups))


def fmt13(gid):
    return (struct.pack('>HHIII', 13, 0, 28, 0, 1)
            + struct.pack('>III', 0x41, 0x48, gid))


def fmt14(gid):
    return (struct.pack('>HII', 14, 30, 1)
            + bytes([0, 0xFE, 0])
            + struct.pack('>II', 0, 21)
            + struct.pack('>I', 1)
            + bytes([0, 0, 0x41])
            + struct.pack('>H', gid))


GOOD12 = (3, 10, fmt12([(0x41, 0x41, 2), (0x48, 0x48, 1)]))


def write_cmap_font(td, subs):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    table = DefaultTable('cmap')
    table.data = cmap_bytes(subs)
    font['cmap'] = table
    path = str(Path(td) / 'cmap.ttf')
    font.save(path)
    return path


def expect_file_bad(label, subs, *needles):
    with tempfile.TemporaryDirectory() as td:
        path = write_cmap_font(td, subs)
        expect_th070(label, lambda: mp.modify_file(
            path, str(Path(td) / 'o.ttf'),
            mp.ModifyConfig(), mp.Payload()), *needles)


def direct_font(td, decompile=True):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    if decompile:
        _cmaps = [t.cmap for t in font['cmap'].tables]
    return font


def expect_direct_bad(label, mutate, *needles, decompile=True):
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, decompile=decompile)
        mutate(font)
        before = set(font.keys())
        try:
            mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and all(n in e.message for n in needles)
                  and set(font.keys()) == before,
                  f"({e.code}: {e.message})")
        except Exception as e:
            check(label, False,
                  f'(未捕捉 {type(e).__name__}: {e})')


def full_roundtrip(td, font):
    cfg, payload = mp.ModifyConfig(), mp.Payload()
    plan = mp.make_plan(font, cfg, payload)
    mp.apply_modify(font, cfg, payload, plan)
    out = str(Path(td) / 'o.ttf')
    font.save(out)
    return TTFont(out, recalcBBoxes=False)


def main() -> int:
    # --- ファイル: 生形式12の参照先欠落 (是正前は
    # glyph00099 として黙って出力された) ---
    for gid in (3, 99):
        with tempfile.TemporaryDirectory() as td:
            bad = write_patched(
                td, lambda d, v=gid: patch_table(
                    d, 'cmap', writes=[(84, '>I', v)]))
            expect_th070(f'ファイル 形式12 gid={gid} '
                         '-> modify_file TH070',
                         lambda: mp.modify_file(
                             bad, str(Path(td) / 'o.ttf'),
                             mp.ModifyConfig(), mp.Payload()),
                         'cmap', '参照先', f'gid={gid}')
    with tempfile.TemporaryDirectory() as td:
        bad = write_patched(td, lambda d: patch_table(
            d, 'cmap', writes=[(84, '>I', 99)]))
        expect_th070('ファイル 形式12 gid=99 -> open_input TH070',
                     lambda: mp.open_input(bad), 'cmap', '参照先')
        expect_th070('ファイル 形式12 gid=99 '
                     '-> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     'cmap', '参照先')
    # グループ末尾だけ範囲外 (0x41..0x50 -> gid 2..17)
    with tempfile.TemporaryDirectory() as td:
        bad = write_patched(td, lambda d: patch_table(
            d, 'cmap', writes=[(80, '>I', 0x50)]))
        expect_th070('ファイル 形式12グループ末尾範囲外 -> TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     '参照先', 'gid=2..17')
    # 形式4 idDelta で gid=99
    with tempfile.TemporaryDirectory() as td:
        bad = write_patched(td, lambda d: patch_table(
            d, 'cmap', writes=[(48, '>h', 34)]))
        expect_th070('ファイル 形式4 idDelta gid=99 -> TH070',
                     lambda: mp.modify_file(
                         bad, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     '形式4', 'gid=99')

    # --- ファイル: 他形式の範囲外 gid・構造不正 ---
    expect_file_bad('ファイル 形式0 gid=99 -> TH070',
                    [(1, 0, fmt0(99)), GOOD12],
                    '形式0', 'gid=99')
    expect_file_bad('ファイル 形式2 gid=99 -> TH070',
                    [(3, 1, fmt2(99)), GOOD12],
                    '形式2', 'gid=99')
    expect_file_bad('ファイル 形式4配列 gid=99 -> TH070',
                    [(3, 1, fmt4_array(99)), GOOD12],
                    '形式4', 'gid=99')
    expect_file_bad('ファイル 形式4配列参照範囲外 -> TH070',
                    [(3, 1, fmt4_array(2, range_offset=100)),
                     GOOD12],
                    '形式4', 'glyphIndexArray')
    expect_file_bad('ファイル 形式6 gid=99 -> TH070',
                    [(1, 0, fmt6(99)), GOOD12],
                    '形式6', 'gid=99')
    expect_file_bad('ファイル 形式13 gid=99 -> TH070',
                    [(0, 6, fmt13(99)), GOOD12],
                    '形式13', 'gid=99')
    expect_file_bad('ファイル 形式14 gid=99 -> TH070',
                    [GOOD12, (0, 5, fmt14(99))],
                    '形式14', 'gid=99')
    expect_file_bad('ファイル 形式8 -> TH070',
                    [(0, 4, fmt8(2)), GOOD12],
                    '形式8', '証明できず')
    expect_file_bad('ファイル 形式10 -> TH070',
                    [(0, 4, fmt10(2)), GOOD12],
                    '形式10', '証明できず')
    expect_file_bad('ファイル 未知形式99 -> TH070',
                    [(3, 1, struct.pack('>HHH', 99, 6, 0)),
                     GOOD12],
                    '形式99', '証明できず')
    expect_file_bad(
        'ファイル 形式4最終セグメント非FFFF -> TH070',
        [(3, 1, fmt4_delta([(0x41, 0x41, 2 - 0x41),
                            (0x48, 0x48, 1 - 0x48)])), GOOD12],
        '形式4', '最終セグメント')
    expect_file_bad(
        'ファイル 形式4セグメント重なり -> TH070',
        [(3, 1, fmt4_delta([(0x41, 0x42, -0x41),
                            (0x42, 0x42, -0x41),
                            (0xFFFF, 0xFFFF, 1)])), GOOD12],
        '形式4', '重なり')
    expect_file_bad(
        'ファイル 形式12グループ重なり -> TH070',
        [(3, 10, fmt12([(0x41, 0x42, 1),
                        (0x42, 0x42, 1)]))],
        '形式12', '重なり')
    expect_file_bad(
        'ファイル 形式12グループ逆転 -> TH070',
        [(3, 10, fmt12([(0x48, 0x41, 1)]))],
        '形式12', '不正')
    expect_file_bad(
        'ファイル 形式12コード範囲外 -> TH070',
        [(3, 10, fmt12([(0x41, 0x110000, 2)]))],
        '形式12', '不正')
    for label, writes, new_len in (
            ('記録数過大', [(2, '>H', 99)], None),
            ('記録offset範囲外', [(8, '>I', 9999)], None),
            ('記録offsetヘッダ内', [(8, '>I', 0)], None),
            ('形式12長さ過大', [(64, '>I', 9999)], None),
            ('テーブル切断60B', [], 60),
            ('テーブル切断4B', [], 4),
            ('テーブル切断0B', [], 0)):
        with tempfile.TemporaryDirectory() as td:
            bad = write_patched(
                td, lambda d, w=writes, n=new_len: patch_table(
                    d, 'cmap', writes=w, new_len=n))
            expect_th070(f'ファイル cmap{label} -> TH070',
                         lambda: mp.open_input(bad), 'cmap')

    # --- 直接 TTFont: 実体化済み辞書の参照先・キー形 ---
    for label, value in (('欠落名', 'ZZZ'), ('空名', ''),
                         ('整数値', 2), ('None値', None),
                         ('float値', 1.0), ('bool値', True)):
        expect_direct_bad(
            f'直接 cmap{label} -> make_plan TH070',
            lambda f, v=value:
            f['cmap'].tables[0].cmap.__setitem__(0x41, v),
            'cmap', '参照先')
    for label, key in (('文字列キー', 'A'), ('Noneキー', None),
                       ('負キー', -1), ('floatキー', 65.5),
                       ('boolキー', True),
                       ('形式4容量超過キー', 0x1F600)):
        expect_direct_bad(
            f'直接 cmap{label} -> make_plan TH070',
            lambda f, k=key:
            f['cmap'].tables[0].cmap.__setitem__(k, 'H'),
            'cmap', 'キー')
    expect_direct_bad(
        '直接 形式12欠落名 -> TH070',
        lambda f: f['cmap'].tables[1].cmap.__setitem__(0x41, 'ZZZ'),
        '形式12', "'ZZZ'")
    expect_direct_bad(
        '直接 形式12コード範囲外キー -> TH070',
        lambda f: f['cmap'].tables[1].cmap.__setitem__(
            0x110000, 'H'),
        '形式12', 'キー')

    # --- 直接 TTFont: cmap テーブル・サブテーブル形 ---
    expect_direct_bad('直接 cmap.tables=None -> TH070',
                      lambda f: setattr(f['cmap'], 'tables', None),
                      'cmap.tables')
    expect_direct_bad(
        '直接 cmap.tables=tuple -> TH070',
        lambda f: setattr(f['cmap'], 'tables',
                          tuple(f['cmap'].tables)),
        'cmap.tables')
    expect_direct_bad('直接 cmap.tables削除 -> TH070',
                      lambda f: delattr(f['cmap'], 'tables'),
                      'cmap.tables')
    expect_direct_bad(
        '直接 cmap.tableVersion文字列 -> TH070',
        lambda f: setattr(f['cmap'], 'tableVersion', 'x'),
        'tableVersion')
    expect_direct_bad(
        '直接 cmap.tableVersion削除 -> TH070',
        lambda f: delattr(f['cmap'], 'tableVersion'),
        'tableVersion')
    expect_direct_bad(
        '直接 サブテーブル形式99 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'format', 99),
        '形式99')
    expect_direct_bad(
        '直接 サブテーブル形式とクラス不一致 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'format', 6),
        'クラスが一致せず')
    expect_direct_bad(
        '直接 サブテーブルplatform文字列 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'platformID', 'x'),
        'platformID')
    expect_direct_bad(
        '直接 サブテーブルlanguage負 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'language', -1),
        'language')
    expect_direct_bad(
        '直接 サブテーブルcmap=None -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'cmap', None),
        '辞書でなく')
    expect_direct_bad(
        '直接 サブテーブルcmap削除 -> TH070',
        lambda f: delattr(f['cmap'].tables[0], 'cmap'),
        '辞書でなく')
    expect_direct_bad(
        '直接 サブテーブルNone混入 -> TH070',
        lambda f: f['cmap'].tables.append(None),
        'cmap サブテーブル')
    expect_direct_bad(
        '直接 形式違い辞書共有 -> TH070',
        lambda f: setattr(f['cmap'].tables[1], 'cmap',
                          f['cmap'].tables[0].cmap),
        '共有')

    # --- 直接 TTFont: 未展開 data 形 ---
    expect_direct_bad(
        '直接 data形式99 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'format', 99),
        '形式99', decompile=False)
    expect_direct_bad(
        '直接 data length不一致 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'length', 20),
        'length', decompile=False)
    expect_direct_bad(
        '直接 dataとcmap辞書併存 -> TH070',
        lambda f: setattr(f['cmap'].tables[0], 'cmap', None),
        '併存', decompile=False)
    expect_direct_bad(
        '直接 data形式12 gid=99 -> TH070',
        lambda f: setattr(
            f['cmap'].tables[1], 'data',
            struct.pack('>III', 0x41, 0x41, 99)
            + struct.pack('>III', 0x48, 0x48, 1)),
        '形式12', 'gid=99', decompile=False)
    expect_direct_bad(
        '直接 data形式12 nGroups不一致 -> TH070',
        lambda f: setattr(f['cmap'].tables[1], 'nGroups', 99),
        '形式12', decompile=False)
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        table = DefaultTable('cmap')
        table.data = cmap_bytes([(3, 10, fmt12([(0x41, 0x41, 99)]))])
        font['cmap'] = table
        expect_th070('直接 DefaultTable生cmap gid=99 -> TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '参照先', 'gid=99')

    # --- 形式14 uvsDict ---
    def add_fmt14(font, uvs_dict):
        sub = CmapSubtable.newSubtable(14)
        sub.platformID, sub.platEncID, sub.language = 0, 5, 0xFF
        sub.cmap = {}
        sub.uvsDict = uvs_dict
        font['cmap'].tables.append(sub)

    expect_direct_bad(
        '直接 形式14 uvsDict欠落名 -> TH070',
        lambda f: add_fmt14(f, {0xFE00: [(0x41, 'ZZZ')]}),
        '形式14', "'ZZZ'")
    expect_direct_bad(
        '直接 形式14 uvsDictキー不正 -> TH070',
        lambda f: add_fmt14(f, {'x': [(0x41, 'A')]}),
        '形式14', 'uvsDict')
    expect_direct_bad(
        '直接 形式14 uvsDict項目形不正 -> TH070',
        lambda f: add_fmt14(f, {0xFE00: [(0x41,)]}),
        '形式14', 'uvsDict')

    # --- post形式3.0・順未導出の辞書形 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        post = font['post']
        post.formatType, post.glyphOrder = 3.0, None
        del font.glyphOrder
        for sub in font['cmap'].tables:
            sub.cmap[0x41] = 'ZZZ'
        expect_th070('post形式3.0順未導出+欠落名 -> TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '参照先', "'ZZZ'")
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        post = font['post']
        post.formatType, post.glyphOrder = 3.0, None
        del font.glyphOrder
        got = full_roundtrip(td, font)
        check('post形式3.0順未導出+正常cmap -> 受理',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})

    # --- 他入口・make_plan後破壊・迂回 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables[0].cmap[0x41] = 'ZZZ'
        expect_th070('cmap欠落名 -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     '参照先')
        expect_th070('cmap欠落名 -> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     '参照先')
        expect_th070('cmap欠落名 -> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     '参照先')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['cmap'].tables[0].cmap[0x41] = 'ZZZ'
        before = set(font.keys())
        expect_th070('make_plan後 cmap欠落名 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '参照先')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td)
        font['cmap'].tables[1].cmap[0x41] = 'ZZZ'
        before = set(font.keys())
        expect_th070('make_plan迂回 cmap欠落名 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     '参照先')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        got = full_roundtrip(td, font)
        check('正常cmap -> 受理・保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_glyph_order(font)
        check('lazy 検査で post・cmap 実体化なし',
              font.tables.get('post') is None
              and font.tables.get('cmap') is None)
        got = full_roundtrip(td, font)
        check('lazy 正常入力 -> 受理・cmap保持',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        got = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> cmap保持',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    # gid=0・.notdef 対応、空 cmap・空辞書
    with tempfile.TemporaryDirectory() as td:
        path = write_cmap_font(
            td, [(3, 10, fmt12([(0x41, 0x41, 0),
                                (0x48, 0x48, 1)]))])
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('生形式12 gid=0対応 -> 受理',
              TTFont(out).getBestCmap() == {0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables[0].cmap[0x41] = '.notdef'
        got = full_roundtrip(td, font)
        check('.notdef対応 -> 受理',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables = []
        got = full_roundtrip(td, font)
        check('空cmap -> 受理 (既存受理維持)',
              got['cmap'].tables == [])
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables[0].cmap = {}
        got = full_roundtrip(td, font)
        check('空辞書サブテーブル -> 受理',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    # 重複記録・同一形式共有・形式6末尾余分・版数・サロゲート
    with tempfile.TemporaryDirectory() as td:
        chunk = fmt12([(0x41, 0x41, 2), (0x48, 0x48, 1)])
        path = write_cmap_font(td, [(3, 10, chunk), (0, 4, chunk)])
        # 2記録が同一 offset を指す形へ書き換える
        data = bytearray(Path(path).read_bytes())
        patched = patch_table(bytes(data), 'cmap',
                              writes=[(16, '>I', 20)])
        Path(path).write_bytes(patched)
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('同一offset重複記録 -> 受理',
              TTFont(out).getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables.append(font['cmap'].tables[0])
        got = full_roundtrip(td, font)
        check('同一サブテーブル重複 -> 受理',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        path = write_cmap_font(
            td, [(1, 0, fmt6(2, extra=b'\x00\x00')), GOOD12])
        out = str(Path(td) / 'o.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        check('形式6末尾余分バイト -> 受理',
              TTFont(out).getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        # compiler180 (F7): cmap 版数非0は出力へ不正版数が保持
        # されるため TH070 化 (compiler80 の既存受理維持を変更)。
        path = write_patched(td, lambda d: patch_table(
            d, 'cmap', writes=[(0, '>H', 1)]))
        out = str(Path(td) / 'o.ttf')
        expect_th070('cmap版数1 -> TH070 (compiler180 F7)',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'cmap 版数')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font['cmap'].tables[1].cmap[0xD800] = 'H'
        got = full_roundtrip(td, font)
        check('サロゲート範囲コード -> 受理 (既存受理維持)',
              got.getBestCmap().get(0xD800) == 'H')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        add_fmt14(font, {0xFE00: [(0x41, 'A'), (0x48, None)]})
        got = full_roundtrip(td, font)
        uvs = [t.uvsDict for t in got['cmap'].tables
               if t.format == 14]
        check('形式14 uvsDict正常 -> 受理',
              uvs == [{0xFE00: [(0x48, None), (0x41, 'A')]}])
    for label, subs in (
            ('形式0正常', [(1, 0, fmt0(2)), GOOD12]),
            ('形式2正常', [(3, 1, fmt2(2)), GOOD12]),
            ('形式4配列正常', [(3, 1, fmt4_array(2)), GOOD12]),
            ('形式6正常', [(1, 0, fmt6(2)), GOOD12]),
            ('形式13正常', [(0, 6, fmt13(2)), GOOD12]),
            ('形式14正常', [GOOD12, (0, 5, fmt14(2))])):
        with tempfile.TemporaryDirectory() as td:
            path = write_cmap_font(td, subs)
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            check(f'生{label} -> 受理',
                  TTFont(out).getBestCmap()
                  == {0x41: 'A', 0x48: 'H'})

    # --- stub 単体 ---
    check('stub cmapなし -> 受理',
          mp._check_glyph_order({}) is None
          and mp._check_glyph_order(SimpleNamespace(
              tables={}, glyphOrder=['.notdef', 'H'])) is None)
    sub = CmapSubtable.newSubtable(4)
    sub.platformID, sub.platEncID, sub.language = 3, 1, 0
    sub.cmap = {0x41: 'ZZZ'}
    cmap_table = table__c_m_a_p()
    cmap_table.tableVersion = 0
    cmap_table.tables = [sub]
    expect_th070('stub cmap欠落名 -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={'cmap': cmap_table},
                     glyphOrder=['.notdef', 'H', 'A'])),
                 '参照先', "'ZZZ'")
    sub.cmap = {0x41: 'A'}
    check('stub cmap正常 -> 受理',
          mp._check_glyph_order(SimpleNamespace(
              tables={'cmap': cmap_table},
              glyphOrder=['.notdef', 'H', 'A'])) is None)

    # --- 実フォント ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} cmap検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_glyph_order(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('cmap') is None)
        order = set(font.getGlyphOrder())
        best = font.getBestCmap() or {}
        check(f'{label} cmap正常・実体化なし',
              unmaterialized
              and all(name in order for name in best.values()),
              f'(numGlyphs={len(order)}, cmap={len(best)})')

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
