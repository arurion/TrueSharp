#!/usr/bin/env python3
"""compiler71: 残FAIL縮小 (系統A)。

head/maxp 版数欄 (tableVersion) の不正。compiler62〜70 は
宣言・長さ・テーブル対・必須テーブル全般・metrics 辞書の
グリフ欠落・値の形/範囲・unitsPerEm の形/範囲・head
固定値欄を是正したが、必須テーブル内容の構造不正全般は
残FAILだった。実測 (是正前): head.tableVersion=0.0・
0.5・2.0 の直接 TTFont もチェックサム整合した同内容の
ファイルも全入口を素通りし不正値のまま出力され、int 1・
True は 1.0 として黙って出力され、文字列・None・属性
欠落は計画を素通りし保存時に未捕捉例外となった。
maxp.tableVersion=0x00005000 (CFF 用の短い形) は直接
TTFont では全入口を素通りし短い maxp のまま出力され、
ファイル経路では欄 (maxStorage 等) が無く modify_file・
modify_source が未捕捉 AttributeError となった。0・
0x00020000・float・bool・文字列・None・属性欠落の直接
TTFont は素通りし保存時に黙って 0x00010000 へ書き換え
られていた (安全側でない既存受理)。

是正は、head.tableVersion が Fixed 1.0 の float でない形
と maxp.tableVersion が 0x00010000 の整数でない形
(bool・int/float の取り違え・文字列・None・属性欠落
含む) を TH070 で止めることである。版数は欄構成と解釈
を決める欄であり、maxp 0.5 は CFF 用の欄構成で glyf
輪郭の前提と両立しないため、固定値へ書き換えて継続
せず構造として読めない入力とする (仕様5.7.1.4節、
compiler62〜70 と同扱い。新規診断コードなし)。判定は
open_input・make_plan・apply_modify・plan_bases
(generate_payload 経由)・program_from_source の全入口で
行い、make_plan 後に壊された形や make_plan を経ない
直接 apply_modify でも部分変更前に止める。正常入力の
生成バイトは不変である。

残FAIL: グリフ順が読めない形での metrics 欠落・値不正、
生バイト列が読めない形の hhea/vhea 宣言・長さ、末尾
余分バイト自体、必須テーブルが存在するが内容が構造
不正な形の全般検証 (個別是正済みの範囲を除く。head の
他欄・maxp 各欄・post 形式等)、後方ジャンプ越し保持
状態、上界証明不能な動的添字/点番号、非単点 FDEF ID、
CVT 規範の本文明記、注釈なし素通り (意図的維持)、
UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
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


def broken_font(td, tag, value):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    font[tag].tableVersion = value
    return font


def main() -> int:
    # --- head.tableVersion 不正: make_plan 冒頭で TH070 ---
    # 是正前は素通りして不正値のまま出力、1.0 への黙った
    # 正規化、または保存時に未捕捉例外だった。
    bad_head = [0.0, 0.5, 2.0, -1.0, 1, True, '1.0', None]
    for value in bad_head:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'head', value)
            before = set(font.keys())
            expect_th070(
                f'head.tableVersion={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'head.tableVersion')
            check(f'head.tableVersion={value!r} で値・テーブル集合不変',
                  font['head'].tableVersion == value
                  and set(font.keys()) == before)
    # --- maxp.tableVersion 不正: make_plan 冒頭で TH070 ---
    bad_maxp = [0x00005000, 0, 0x00020000, 0x00010001,
                1.0, True, 'x', None]
    for value in bad_maxp:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'maxp', value)
            before = set(font.keys())
            expect_th070(
                f'maxp.tableVersion={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'maxp.tableVersion')
            check(f'maxp.tableVersion={value!r} で値・テーブル集合不変',
                  font['maxp'].tableVersion == value
                  and set(font.keys()) == before)
    # --- 属性欠落 ---
    for tag in ('head', 'maxp'):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            delattr(font[tag], 'tableVersion')
            expect_th070(f'{tag}.tableVersion属性欠落 -> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         f'{tag}.tableVersion')

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for tag, value in (('head', 2.0), ('maxp', 0x00005000)):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, tag, value)
            expect_th070(
                f'{tag}.tableVersion={value!r} -> plan_bases TH070',
                lambda: mp.plan_bases(font, mp.ModifyConfig(),
                                      False),
                f'{tag}.tableVersion')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, tag, value)
            expect_th070(
                f'{tag}.tableVersion={value!r} '
                '-> generate_payload TH070',
                lambda: gen.generate_payload(
                    font, mp.ModifyConfig(), gen.Program()),
                f'{tag}.tableVersion')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, tag, value)
            expect_th070(
                f'{tag}.tableVersion={value!r} '
                '-> program_from_source TH070',
                lambda: srcmod.program_from_source(
                    font, GLYPH_SRC, mp.ModifyConfig()),
                f'{tag}.tableVersion')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['maxp'].tableVersion = 0x00005000
        before = set(font.keys())
        expect_th070('make_plan後 maxp.tableVersion=0x5000 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'maxp.tableVersion')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 'head', 0.0)
        expect_th070('make_plan迂回 head.tableVersion=0.0 '
                     '-> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'head.tableVersion')

    # --- ファイル経路も TH070 (是正前は head は不正値のまま
    #     出力、maxp 0.5 は未捕捉 AttributeError だった。
    #     他の形は保存時に正常値へ正規化されファイルとして
    #     は正常になるため対象外) ---
    for tag, value in (('head', 0.0), ('head', 2.0),
                       ('maxp', 0x00005000)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            font[tag].tableVersion = value
            bad_path = str(Path(td) / 'bad.ttf')
            font.save(bad_path)
            expect_th070(
                f'ファイル {tag}.tableVersion={value!r} '
                '-> open_input TH070',
                lambda: mp.open_input(bad_path),
                f'{tag}.tableVersion')
            expect_th070(
                f'ファイル {tag}.tableVersion={value!r} '
                '-> modify_file TH070',
                lambda: mp.modify_file(
                    bad_path, str(Path(td) / 'o.ttf'),
                    mp.ModifyConfig(), mp.Payload()),
                f'{tag}.tableVersion')
            expect_th070(
                f'ファイル {tag}.tableVersion={value!r} '
                '-> modify_source TH070',
                lambda: srcmod.modify_source(
                    bad_path, str(Path(td) / 'o2.ttf'),
                    mp.ModifyConfig(), GLYPH_SRC),
                f'{tag}.tableVersion')

    # --- 正常値は従来どおり受理・保持 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        out = str(Path(td) / 'o.ttf')
        font.save(out)
        saved = TTFont(out, recalcBBoxes=False)
        check('正常値 -> head/maxp tableVersion保持',
              saved['head'].tableVersion == 1.0
              and saved['maxp'].tableVersion == 0x00010000)

    # --- stub 単体 ---
    check('stub 正常値 -> 受理',
          mp._check_table_versions(
              {'head': SimpleNamespace(tableVersion=1.0),
               'maxp': SimpleNamespace(tableVersion=0x00010000)})
          is None)
    expect_th070('stub head欠落 -> TH070',
                 lambda: mp._check_table_versions(
                     {'maxp': SimpleNamespace(
                         tableVersion=0x00010000)}),
                 'head')
    expect_th070('stub maxp欠落 -> TH070',
                 lambda: mp._check_table_versions(
                     {'head': SimpleNamespace(tableVersion=1.0)}),
                 'maxp')
    expect_th070('stub head.tableVersion属性欠落 -> TH070',
                 lambda: mp._check_table_versions(
                     {'head': SimpleNamespace(),
                      'maxp': SimpleNamespace(
                          tableVersion=0x00010000)}),
                 'head.tableVersion')
    expect_th070('stub maxp.tableVersion属性欠落 -> TH070',
                 lambda: mp._check_table_versions(
                     {'head': SimpleNamespace(tableVersion=1.0),
                      'maxp': SimpleNamespace()}),
                 'maxp.tableVersion')
    expect_th070('stub head.tableVersion=1 (int) -> TH070',
                 lambda: mp._check_table_versions(
                     {'head': SimpleNamespace(tableVersion=1),
                      'maxp': SimpleNamespace(
                          tableVersion=0x00010000)}),
                 'head.tableVersion')
    expect_th070('stub maxp.tableVersion=1.0 (float) -> TH070',
                 lambda: mp._check_table_versions(
                     {'head': SimpleNamespace(tableVersion=1.0),
                      'maxp': SimpleNamespace(tableVersion=1.0)}),
                 'maxp.tableVersion')

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        saved = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> 版数欄保持',
              saved['head'].tableVersion == 1.0
              and saved['maxp'].tableVersion == 0x00010000)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_table_versions(font)
        check('lazy 検査で hmtx 実体化なし',
              font.tables.get('hmtx') is None)
    # 実フォント: 版数欄正常・lazy hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 版数欄検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_table_versions(font)
        check(f'{label} 版数欄正常・hmtx実体化なし',
              font['head'].tableVersion == 1.0
              and font['maxp'].tableVersion == 0x00010000
              and font.tables.get('hmtx') is None)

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
