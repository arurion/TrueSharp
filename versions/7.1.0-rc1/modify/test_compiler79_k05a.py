#!/usr/bin/env python3
"""compiler79 系統A: 残FAIL縮小。

逆引きキャッシュ (_reverseGlyphOrderDict) の陳腐化。
compiler78 は glyphOrder 重複・空名・None と
post.glyphOrder 一時属性を閉じたが、逆引きキャッシュの
陳腐化は残FAILだった。実測 (是正前): cmap を実体化し
逆引きを構築したうえで glyphOrder を setGlyphOrder を
経ずに代入・その場書換えで H/A 入れ替えると全入口を
素通りし、保存・再読込で U+0041/U+0048 の指すグリフが
黙って入れ替わった (壊れた出力の黙った生成)。改名形は
gid 対応のまま名前だけ化け、手で置いた値違いも同じ
入れ替わり、float/文字列値・辞書でない形は保存時に
未捕捉 TypeError、欠落・空・余分・bool 値は黙って
受理された。post 一時属性と食い違う形、post 形式3.0
一時属性 None や lazy 未キャッシュへ手で置いた形は、
順が未導出のため対応を証明できなかった。

是正は、逆引きキャッシュが存在する場合はグリフ順
(キャッシュ済み font.glyphOrder、または font
未キャッシュ時の post.glyphOrder 一時属性) と完全一致
する辞書であることを TH070 で止めることである。順が
未導出の形にキャッシュだけがある形も証明不能として
TH070 とし、lazy 入力は実体化しない。正規の構築
(getReverseGlyphMap) の完全一致、setGlyphOrder
(キャッシュ削除)、キャッシュ不在、tuple の順、辞書
派生形は既存受理として維持する。判定は
_check_glyph_order 内で全入口 (open_input・make_plan・
apply_modify・plan_bases・generate_payload・
program_from_source) 共通に行い、make_plan 後破壊・
make_plan 迂回でも部分変更前に止める。正常入力の
生成バイトは不変である。

残FAIL: cmap の参照先欠落、loca の値自体、実体化済み
post での numGlyphs 欄不整合 (欄を保持しないため証明
不能)、glyf テーブル側 glyphOrder 属性の陳腐化、
必須テーブル内容の構造不正全般の残り、後方ジャンプ
越し保持状態、上界証明不能な動的添字/点番号、非単点
FDEF ID、CVT 規範の本文明記、注釈なし素通り (意図的
維持)、UNINTEGRATED 3件。失敗は FAIL 明示・非0終了。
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
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
REV = '_reverseGlyphOrderDict'


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT), ('A', 0x41, RECT)],
                  [1000, 1000], lsbs=[100, 100])


def direct_font(td, cache=True, cmap=False, reverse=False):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    font = TTFont(base, recalcBBoxes=False)
    if cache:
        _order = font.getGlyphOrder()
    if cmap:
        _cmap = font['cmap'].tables[0].cmap
    if reverse:
        _rev = font.getReverseGlyphMap()
    return font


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


def expect_bad(label, mutate, *needles, cmap=False,
               reverse=False):
    """直接 TTFont の逆引き不正 -> make_plan TH070、
    テーブル集合は不変。"""
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cmap=cmap, reverse=reverse)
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
    # --- 陳腐化: 順の代入・その場書換え (是正前は cmap の
    # 指すグリフが黙って入れ替わった) ---
    expect_bad(
        '逆引き構築後 glyphOrder代入入替 -> make_plan TH070',
        lambda f: setattr(f, 'glyphOrder',
                          ['.notdef', 'A', 'H']),
        REV, '一致せず', cmap=True, reverse=True)
    expect_bad(
        '逆引き構築後 glyphOrderその場入替 -> TH070',
        lambda f: f.glyphOrder.__setitem__(
            slice(1, 3), ['A', 'H']),
        REV, '一致せず', cmap=True, reverse=True)
    expect_bad(
        '逆引き構築後 glyphOrderその場改名 -> TH070',
        lambda f: f.glyphOrder.__setitem__(1, 'X'),
        REV, "'X'", cmap=True, reverse=True)
    expect_bad(
        '逆引き構築後 glyphOrder代入改名 -> TH070',
        lambda f: setattr(f, 'glyphOrder',
                          ['.notdef', 'X', 'A']),
        REV, "'X'", cmap=True, reverse=True)

    # --- 手で置いた逆引きの形 ---
    for label, value, needle in (
            ('値入替', {'.notdef': 0, 'H': 2, 'A': 1},
             '一致せず'),
            ('欠落', {'.notdef': 0, 'H': 1}, '件数'),
            ('空', {}, '件数'),
            ('余分', {'.notdef': 0, 'H': 1, 'A': 2, 'X': 5},
             '件数'),
            ('同件数・別キー', {'.notdef': 0, 'X': 1, 'A': 2},
             "'H'"),
            ('bool値', {'.notdef': 0, 'H': True, 'A': 2},
             '一致せず'),
            ('float値', {'.notdef': 0, 'H': 1.0, 'A': 2},
             '一致せず'),
            ('文字列値', {'.notdef': 0, 'H': '1', 'A': 2},
             '一致せず'),
            ('負値', {'.notdef': 0, 'H': -1, 'A': 2},
             '一致せず'),
            ('None', None, '辞書でなく'),
            ('list', [0, 1, 2], '辞書でなく'),
            ('文字列', 'abc', '辞書でなく')):
        expect_bad(
            f'逆引き{label} -> make_plan TH070',
            lambda f, v=value: setattr(f, REV, v),
            REV, needle, cmap=True)

    # --- 順が未導出の形にキャッシュだけある形 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        _post = font['post']     # 一時属性あり・font未キャッシュ
        font._reverseGlyphOrderDict = {
            '.notdef': 0, 'H': 2, 'A': 1}
        expect_th070('post一時属性と食い違う逆引き -> TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     REV, 'post.glyphOrder')
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        post = font['post']
        post.formatType = 3.0
        post.glyphOrder = None
        font._reverseGlyphOrderDict = {
            '.notdef': 0, 'H': 1, 'A': 2}
        expect_th070('post形式3.0一時属性None+逆引き -> TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     REV, '証明できず')
    for label, value in (
            ('陳腐化', {'.notdef': 0, 'H': 2, 'A': 1}),
            ('正しい対応', {'.notdef': 0, 'H': 1, 'A': 2})):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            font._reverseGlyphOrderDict = value
            expect_th070(
                f'lazy手置き逆引き ({label}) -> TH070',
                lambda: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                REV, '証明できず')
            check(f'lazy手置き逆引き ({label}) で実体化なし',
                  font.tables.get('post') is None
                  and font.tables.get('cmap') is None)

    # --- 他入口でも TH070 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cmap=True, reverse=True)
        font.glyphOrder = ['.notdef', 'A', 'H']
        expect_th070('逆引き陳腐化 -> plan_bases TH070',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     REV)
        expect_th070('逆引き陳腐化 -> generate_payload TH070',
                     lambda: gen.generate_payload(
                         font, mp.ModifyConfig(), gen.Program()),
                     REV)
        expect_th070('逆引き陳腐化 -> program_from_source TH070',
                     lambda: srcmod.program_from_source(
                         font, GLYPH_SRC),
                     REV)

    # --- make_plan 後破壊・make_plan 迂回でも部分変更前 ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cmap=True, reverse=True)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(font, cfg, payload)
        font.glyphOrder = ['.notdef', 'A', 'H']
        before = set(font.keys())
        expect_th070('make_plan後 glyphOrder入替 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     REV, '一致せず')
        check('make_plan後破壊でテーブル集合不変',
              set(font.keys()) == before)
    with tempfile.TemporaryDirectory() as td:
        good = direct_font(td)
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan = mp.make_plan(good, cfg, payload)
        font = direct_font(td, cmap=True)
        font._reverseGlyphOrderDict = {
            '.notdef': 0, 'H': 2, 'A': 1}
        before = set(font.keys())
        expect_th070('make_plan迂回 逆引き値入替 '
                     '-> apply_modify TH070',
                     lambda: mp.apply_modify(
                         font, cfg, payload, plan),
                     REV, '一致せず')
        check('make_plan迂回でテーブル集合不変',
              set(font.keys()) == before)

    # --- 既存受理は従来どおり ---
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cmap=True, reverse=True)
        got = full_roundtrip(td, font)
        check('逆引き完全一致 -> 受理・cmap保持',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font.glyphOrder = ('.notdef', 'H', 'A')
        font._reverseGlyphOrderDict = {
            '.notdef': 0, 'H': 1, 'A': 2}
        got = full_roundtrip(td, font)
        check('tuple順+逆引き完全一致 -> 受理',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cmap=True, reverse=True)
        font.setGlyphOrder(['.notdef', 'A', 'H'])
        check('setGlyphOrderで逆引き削除',
              not hasattr(font, REV))
        got = full_roundtrip(td, font)
        check('setGlyphOrder入替 -> 受理・順保持',
              got.getGlyphOrder() == ['.notdef', 'A', 'H'])
    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td, cache=False)
        _post = font['post']
        font._reverseGlyphOrderDict = {
            '.notdef': 0, 'H': 1, 'A': 2}
        got = full_roundtrip(td, font)
        check('post一時属性と一致する逆引き -> 受理',
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})

    class RevDict(dict):
        pass

    with tempfile.TemporaryDirectory() as td:
        font = direct_font(td)
        font._reverseGlyphOrderDict = RevDict(
            {'.notdef': 0, 'H': 1, 'A': 2})
        got = full_roundtrip(td, font)
        check('辞書派生形の逆引き完全一致 -> 受理',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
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
              got.getGlyphOrder() == ['.notdef', 'H', 'A']
              and got.getBestCmap() == {0x41: 'A', 0x48: 'H'})
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        got = TTFont(out, recalcBBoxes=False)
        check('正常入力 modify_source -> cmap保持',
              got.getBestCmap() == {0x41: 'A', 0x48: 'H'})

    # --- stub 単体 ---
    check('stub 逆引きなし -> 受理',
          mp._check_glyph_order(SimpleNamespace(
              tables={}, glyphOrder=['.notdef', 'H'])) is None)
    check('stub 逆引き完全一致 -> 受理',
          mp._check_glyph_order(SimpleNamespace(
              tables={}, glyphOrder=['.notdef', 'H'],
              _reverseGlyphOrderDict={'.notdef': 0, 'H': 1}))
          is None)
    expect_th070('stub 逆引き陳腐化 -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={}, glyphOrder=['.notdef', 'H'],
                     _reverseGlyphOrderDict={
                         '.notdef': 0, 'H': 0})),
                 REV, '一致せず')
    expect_th070('stub 順なし+逆引き -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={},
                     _reverseGlyphOrderDict={'.notdef': 0})),
                 REV, '証明できず')
    expect_th070('stub 逆引き非辞書 -> TH070',
                 lambda: mp._check_glyph_order(SimpleNamespace(
                     tables={}, glyphOrder=['.notdef'],
                     _reverseGlyphOrderDict=None)),
                 REV, '辞書でなく')

    # --- 実フォント ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 逆引き検査 '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_glyph_order(font)
        unmaterialized = (font.tables.get('post') is None
                          and font.tables.get('cmap') is None)
        order = font.getGlyphOrder()
        reverse = font.getReverseGlyphMap()
        mp._check_glyph_order(font)
        check(f'{label} 逆引き正常・実体化なし',
              unmaterialized
              and len(reverse) == len(order)
              and all(reverse[name] == gid
                      for gid, name in enumerate(order)),
              f'(numGlyphs={len(order)})')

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
