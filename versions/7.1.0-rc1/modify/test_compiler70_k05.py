#!/usr/bin/env python3
"""compiler70: 残FAIL縮小 (系統A)。

head 固定値欄 (magicNumber / glyphDataFormat) の不正。
compiler62〜69 は宣言・長さ・テーブル対・必須テーブル
全般・metrics 辞書のグリフ欠落・値の形/範囲・
unitsPerEm の形/範囲を是正したが、必須テーブル内容の
構造不正全般は残FAILだった。実測 (是正前):
magicNumber=0・0x5F0F3CF4、glyphDataFormat=1・-1・32767
の直接 TTFont も、チェックサム整合した同内容のファイル
も、open_input・make_plan・plan_bases・generate_payload・
program_from_source・apply_modify を素通りし、不正値の
まま保存・出力された (安全側でない既存受理)。True は
magicNumber=1・glyphDataFormat=1、False は
glyphDataFormat=0 として黙って出力された。float・
文字列・None・属性欠落は計画を素通りし保存時に未捕捉
例外となった。

是正は、magicNumber が 0x5F0F3CF5 の整数でない形と
glyphDataFormat が 0 の整数でない形 (bool・float・
文字列・None・属性欠落含む) を TH070 で止めることで
ある。magicNumber が固定値でない head は head テーブル
として検証できず、glyphDataFormat が 0 でない形は未知の
グリフデータ形式で glyf 解釈の前提が成り立たないため、
固定値へ書き換えて継続せず構造として読めない入力と
する (仕様5.7.1.4節、compiler62〜69 と同扱い。新規
診断コードなし)。判定は open_input・make_plan・
apply_modify・plan_bases (generate_payload 経由)・
program_from_source の全入口で行い、make_plan 後に
壊された形や make_plan を経ない直接 apply_modify でも
部分変更前に止める。正常入力の生成バイトは不変である。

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
MAGIC = 0x5F0F3CF5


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


def broken_font(td, field, value):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    setattr(font['head'], field, value)
    return font


def main() -> int:
    # --- magicNumber 不正: make_plan 冒頭で TH070 ---
    # 是正前は素通りして不正値のまま出力、または保存時に
    # 未捕捉例外だった。
    bad_magic = [0, 1, MAGIC - 1, MAGIC + 1, -1,
                 True, float(MAGIC), 'x', None]
    for value in bad_magic:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'magicNumber', value)
            before = set(font.keys())
            expect_th070(
                f'magicNumber={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'magicNumber')
            check(f'magicNumber={value!r} で値・テーブル集合不変',
                  font['head'].magicNumber == value
                  and set(font.keys()) == before)
    # --- glyphDataFormat 不正: make_plan 冒頭で TH070 ---
    bad_glyph = [1, -1, 32767, -32768,
                 True, False, 0.0, '0', None]
    for value in bad_glyph:
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, 'glyphDataFormat', value)
            before = set(font.keys())
            expect_th070(
                f'glyphDataFormat={value!r} -> make_plan TH070',
                lambda: mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()),
                'glyphDataFormat')
            check(f'glyphDataFormat={value!r} で値・テーブル集合不変',
                  font['head'].glyphDataFormat == value
                  and set(font.keys()) == before)
    # --- 属性欠落 ---
    for field in ('magicNumber', 'glyphDataFormat'):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            delattr(font['head'], field)
            expect_th070(f'{field}属性欠落 -> make_plan TH070',
                         lambda: mp.make_plan(
                             font, mp.ModifyConfig(), mp.Payload()),
                         field)

    # --- 他入口 (plan_bases / generate_payload /
    #     program_from_source) でも TH070 ---
    for field, value in (('magicNumber', 0),
                         ('glyphDataFormat', 1)):
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, field, value)
            expect_th070(
                f'{field}={value} -> plan_bases TH070',
                lambda: mp.plan_bases(font, mp.ModifyConfig(),
                                      False),
                field)
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, field, value)
            expect_th070(
                f'{field}={value} -> generate_payload TH070',
                lambda: gen.generate_payload(
                    font, mp.ModifyConfig(), gen.Program()),
                field)
        with tempfile.TemporaryDirectory() as td:
            font = broken_font(td, field, value)
            expect_th070(
                f'{field}={value} -> program_from_source TH070',
                lambda: srcmod.program_from_source(
                    font, GLYPH_SRC, mp.ModifyConfig()),
                field)

    # --- make_plan 後破壊 / make_plan 迂回でも apply で止まる ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font['head'].glyphDataFormat = 1
        before = set(font.keys())
        expect_th070('make_plan後 glyphDataFormat=1 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'glyphDataFormat')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        intact = TTFont(base, recalcBBoxes=False)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(intact, cfg, payload)
        font = broken_font(td, 'magicNumber', 0)
        expect_th070('make_plan迂回 magicNumber=0 -> apply TH070',
                     lambda: mp.apply_modify(font, cfg, payload,
                                             plan),
                     'magicNumber')

    # --- ファイル経路も TH070 (是正前は素通りして
    #     不正値のまま出力されていた) ---
    for field, value in (('magicNumber', 0),
                         ('glyphDataFormat', 1)):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            setattr(font['head'], field, value)
            bad_path = str(Path(td) / 'bad.ttf')
            font.save(bad_path)
            expect_th070(
                f'ファイル {field}={value} -> open_input TH070',
                lambda: mp.open_input(bad_path), field)
            expect_th070(
                f'ファイル {field}={value} -> modify_file TH070',
                lambda: mp.modify_file(
                    bad_path, str(Path(td) / 'o.ttf'),
                    mp.ModifyConfig(), mp.Payload()),
                field)
            expect_th070(
                f'ファイル {field}={value} -> modify_source TH070',
                lambda: srcmod.modify_source(
                    bad_path, str(Path(td) / 'o2.ttf'),
                    mp.ModifyConfig(), GLYPH_SRC),
                field)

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
        head = TTFont(out, recalcBBoxes=False)['head']
        check('正常値 -> magicNumber/glyphDataFormat保持',
              head.magicNumber == MAGIC
              and head.glyphDataFormat == 0)

    # --- stub 単体 ---
    check('stub 正常値 -> 受理',
          mp._check_head_fixed_fields(
              {'head': SimpleNamespace(magicNumber=MAGIC,
                                       glyphDataFormat=0)})
          is None)
    expect_th070('stub head欠落 -> TH070',
                 lambda: mp._check_head_fixed_fields({}),
                 'head')
    expect_th070('stub magicNumber属性欠落 -> TH070',
                 lambda: mp._check_head_fixed_fields(
                     {'head': SimpleNamespace(glyphDataFormat=0)}),
                 'magicNumber')
    expect_th070('stub glyphDataFormat属性欠落 -> TH070',
                 lambda: mp._check_head_fixed_fields(
                     {'head': SimpleNamespace(magicNumber=MAGIC)}),
                 'glyphDataFormat')
    expect_th070('stub glyphDataFormat=False -> TH070',
                 lambda: mp._check_head_fixed_fields(
                     {'head': SimpleNamespace(
                         magicNumber=MAGIC, glyphDataFormat=False)}),
                 'glyphDataFormat')

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        head = TTFont(out, recalcBBoxes=False)['head']
        check('正常入力 modify_source -> 固定値欄保持',
              head.magicNumber == MAGIC
              and head.glyphDataFormat == 0)
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_head_fixed_fields(font)
        check('lazy 検査で hmtx 実体化なし',
              font.tables.get('hmtx') is None)
    # 実フォント: 固定値・lazy hmtx 実体化なし。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 固定値欄検査 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_head_fixed_fields(font)
        check(f'{label} 固定値欄正常・hmtx実体化なし',
              font['head'].magicNumber == MAGIC
              and font['head'].glyphDataFormat == 0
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
