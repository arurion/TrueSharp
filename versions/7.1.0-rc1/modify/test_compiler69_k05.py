#!/usr/bin/env python3
"""compiler69: 残FAIL縮小 (系統A)。

head.unitsPerEm の形・範囲の不正。compiler62〜68 は
宣言・長さ・テーブル対・必須テーブル全般・metrics 辞書の
グリフ欠落・値の形/範囲を是正したが、unitsPerEm 範囲外の
直接 TTFont 素通りは残FAILだった。実測 (是正前): 直接
TTFont で unitsPerEm を 0・1・15・16385・65535 にすると
make_plan・plan_bases・generate_payload・
program_from_source・apply_modify を素通りし範囲外のまま
保存・出力され、True/False は 1/0 として黙って出力された
(仕様5.7.1.1節・5.7.6節の「範囲外は TH070」違反)。
65536以上・負・float・文字列・None は計画を素通りし保存時
またはソース変換時に未捕捉例外となり、属性欠落は
make_plan 内で未捕捉 AttributeError となった。ファイル
経路 (open_input) は従来から範囲外を TH070 としていた。

是正は、unitsPerEm が 16..16384 の整数でない形 (bool・
float・文字列・None・属性欠落含む) を、他のテーブルから
一意に定まらず修復できないため構造として読めない入力と
して TH070 で止めることである (仕様5.7.1節の loca 切断・
glyf 切断、compiler62〜68 と同扱い。新規診断コードなし)。
判定は open_input・make_plan・apply_modify・plan_bases
(generate_payload 経由)・program_from_source の全入口で
行い、make_plan 後に壊された形や make_plan を経ない直接
apply_modify でも部分変更前に止める。境界値 16・16384 と
正常入力の生成バイトは不変である。

残FAIL: グリフ順が読めない形での metrics 欠落・値不正、
生バイト列が読めない形の hhea/vhea 宣言・長さ、末尾余分
バイト自体、必須テーブルが存在するが内容が構造不正な形の
全般検証 (個別是正済みの範囲を除く)、後方ジャンプ越し
保持状態、上界証明不能な動的添字/点番号、非単点 FDEF ID、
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


def broken_font(td, value):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    font['head'].unitsPerEm = value
    return font


def main() -> int:
    # --- unitsPerEm 不正: make_plan 冒頭で TH070 ---
    # 是正前は素通りして範囲外のまま出力、または保存時に
    # 未捕捉例外だった。
    bad = [0, 1, 15, 16385, 65535, 65536, -1,
           2048.0, 1000.5, True, False, '2048', None]
    for value in bad:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            before = set(font.keys())
            expect_th070(
                f'unitsPerEm={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'unitsPerEm')
            check(f'unitsPerEm={value!r} で値・テーブル集合不変',
                  font['head'].unitsPerEm == value
                  and set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        del font['head'].unitsPerEm
        expect_th070('unitsPerEm属性欠落 -> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'unitsPerEm')

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for value in (0, '2048'):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'unitsPerEm={value!r} -> plan_bases TH070',
                lambda: mp.plan_bases(font, mp.ModifyConfig(),
                                      False),
                'unitsPerEm')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'unitsPerEm={value!r} -> generate_payload TH070',
                lambda: gen.generate_payload(
                    font, mp.ModifyConfig(), gen.Program()),
                'unitsPerEm')
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            expect_th070(
                f'unitsPerEm={value!r} -> program_from_source TH070',
                lambda: srcmod.program_from_source(
                    font, GLYPH_SRC, mp.ModifyConfig()),
                'unitsPerEm')

    # --- make_plan 後破壊 / make_plan 迂回でも apply で止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['head'].unitsPerEm = 15
        before = set(font.keys())
        expect_th070('make_plan後 unitsPerEm=15 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'unitsPerEm')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 0)
        expect_th070('make_plan迂回 unitsPerEm=0 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'unitsPerEm')

    # --- ファイル経路は従来どおり TH070 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['head'].unitsPerEm = 15
        bad_path = str(Path(td) / 'bad.ttf')
        font.save(bad_path)
        expect_th070('ファイル unitsPerEm=15 -> open_input TH070',
                     lambda: mp.open_input(bad_path),
                     'unitsPerEm=15')
        expect_th070('ファイル unitsPerEm=15 -> modify_file TH070',
                     lambda: mp.modify_file(
                         bad_path, str(Path(td) / 'o.ttf'),
                         mp.ModifyConfig(), mp.Payload()),
                     'unitsPerEm=15')
        expect_th070('ファイル unitsPerEm=15 -> modify_source TH070',
                     lambda: srcmod.modify_source(
                         bad_path, str(Path(td) / 'o2.ttf'),
                         mp.ModifyConfig(), GLYPH_SRC),
                     'unitsPerEm=15')

    # --- 境界値・正常値は従来どおり受理・保持 ---
    for value in (16, 1000, 2048, 16384):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, value)
            cfg, payload = mp.ModifyConfig(), mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            mp.apply_modify(font, cfg, payload, plan)
            out = str(Path(td) / 'o.ttf')
            font.save(out)
            got = TTFont(out, recalcBBoxes=False)['head'].unitsPerEm
            check(f'unitsPerEm={value} 境界/正常値 -> 保持',
                  plan.upem == value and got == value)

    # --- stub 単体 ---
    check('stub unitsPerEm=2048 -> 2048',
          mp._check_units_per_em(
              {'head': SimpleNamespace(unitsPerEm=2048)}) == 2048)
    expect_th070('stub head欠落 -> TH070',
                 lambda: mp._check_units_per_em({}),
                 'head')
    expect_th070('stub unitsPerEm属性欠落 -> TH070',
                 lambda: mp._check_units_per_em(
                     {'head': SimpleNamespace()}),
                 'unitsPerEm')
    expect_th070('stub unitsPerEm=True -> TH070',
                 lambda: mp._check_units_per_em(
                     {'head': SimpleNamespace(unitsPerEm=True)}),
                 'unitsPerEm')

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        check('正常入力 modify_source -> unitsPerEm保持',
              TTFont(out, recalcBBoxes=False)['head'].unitsPerEm
              == 2048)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        upem = mp._check_units_per_em(font)
        check('lazy 検査で hmtx 実体化なし・値取得',
              upem == 2048 and font.tables.get('hmtx') is None)
    # 実フォント: 範囲内・lazy hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} unitsPerEm検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        upem = mp._check_units_per_em(font)
        check(f'{label} unitsPerEm範囲内・hmtx実体化なし',
              16 <= upem <= 16384
              and font.tables.get('hmtx') is None,
              f'(upem={upem})')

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
