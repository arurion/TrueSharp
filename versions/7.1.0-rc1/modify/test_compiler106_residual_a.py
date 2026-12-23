#!/usr/bin/env python3
"""compiler106 系統A: glyph_point_count の glyf 欠落・実体 None 是正。

残FAIL「glyph_point_count の glyf 欠落・実体 None」を是正
した。実測 (是正前、3グリフ合成フォントの構築形・reader
残存形・lazy 形と WOFF 読込形): glyf 欠落は全形で未捕捉
KeyError、glyf 実体 None は構築形で未捕捉 KeyError、
reader 残存形・lazy 形・WOFF 形では生バイト列から黙って
復活して点数4を受理した (実体化の有無で結果が変わる)。
対象グリフの辞書欠落・実体 None・glyf.glyphs=None/{} も
未捕捉 KeyError/TypeError/AttributeError、glyf 実体が
str/int/list/dict の形も未捕捉例外だった。未知版 OS/2 の
生バイト保持は意味が定まる保持形、cmap.tables=None 等の
cmap 実体構造不正は対象限定入口の境界設計を伴う別項目
のため今回の対象にしていない (残FAILとして維持)。

是正は、対象限定入口 glyph_point_count が結果の決定に
必要な glyf (対象グリフの辞書項目を含む) の欠落・実体
None を、全入口の必須テーブル判定と同一文面の既存コード
TH070 (新規診断なし。compiler104 の extract_outline・
cap_height_ref と同境界) で、実体化で None が置き換わる
前に止めることである。診断優先順は extract_outline と
同じく glyf TH070 が gid TH071 (compiler105) より先で、
結果に不要なテーブル (cmap・maxp・head・post 等) の
欠落・実体 None と WOFF 読込形・lazy 未実体化の既存受理
は維持する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜105 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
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
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
NOTO_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT_H), ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])


def expect_code(label, fn, code, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == code
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='constructed'):
    """form: constructed (reader なし) / reader (実体化済み・
    reader 残存) / lazy (未実体化)。"""
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
    else:
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        if form == 'constructed':
            font.reader = None
    mutate(font)
    return font


def drop(*tags):
    def mutate(font):
        for tag in tags:
            del font[tag]
    return mutate


def entity_none(*tags):
    def mutate(font):
        for tag in tags:
            font.tables[tag] = None
    return mutate


def main() -> int:
    forms = ('constructed', 'reader', 'lazy')
    form_label = {'constructed': '構築形', 'reader': 'reader残存形',
                  'lazy': 'lazy形'}

    # --- glyf 欠落・実体 None は TH070 (是正前は未捕捉
    # KeyError、reader 残存の実体 None は黙って復活して受理) ---
    for form in forms:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop('glyf'), form=form)
            expect_code(
                f'glyf欠落 {form_label[form]} -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, '必須テーブル glyf がない')
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none('glyf'), form=form)
            expect_code(
                f'glyf実体None {form_label[form]} -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, '必須テーブル glyf の実体が None')
            check(f'glyf実体None {form_label[form]} 拒否で復活なし',
                  font.tables.get('glyf') is None)
    # 正常形は全形で従来どおり受理し点数が正しい。
    for form in forms:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, form=form)
            check(f'正常 {form_label[form]} gid=0・1・2 受理 (8・4・4点)',
                  mp.glyph_point_count(font, 0) == 8
                  and mp.glyph_point_count(font, 1) == 4
                  and mp.glyph_point_count(font, 2) == 4)

    # --- 対象グリフの辞書欠落・実体 None も同じ TH070 ---
    # (是正前は未捕捉 KeyError/TypeError/AttributeError)
    glyph_mutations = (
        ('glyf辞書からH削除',
         lambda f: f['glyf'].glyphs.__delitem__('H')),
        ('glyf.glyphs=None',
         lambda f: setattr(f['glyf'], 'glyphs', None)),
        ('glyf.glyphs={}',
         lambda f: setattr(f['glyf'], 'glyphs', {})),
        ('対象グリフ実体None',
         lambda f: f['glyf'].glyphs.__setitem__('H', None)),
        ('glyf実体=str',
         lambda f: f.tables.__setitem__('glyf', 'x')),
        ('glyf実体=int',
         lambda f: f.tables.__setitem__('glyf', 123)),
        ('glyf実体=list',
         lambda f: f.tables.__setitem__('glyf', [])),
        ('glyf実体=dict',
         lambda f: f.tables.__setitem__('glyf', {})),
    )
    for label, mutate in glyph_mutations:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_code(
                f'{label} -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, "glyf にグリフ 'H' がなく")
    # tables 自体が読めない形も glyf 欠落として TH070
    # (extract_outline と同一境界)。
    for label, mutate in (
            ('tables削除', lambda f: delattr(f, 'tables')),
            ('tables=None', lambda f: setattr(f, 'tables', None)),
            ('tables={}', lambda f: setattr(f, 'tables', {}))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_code(
                f'{label} -> TH070',
                lambda font=font: mp.glyph_point_count(font, 1),
                mp.TH070, '必須テーブル glyf がない')

    # --- 診断優先順: glyf TH070 が gid TH071 より先
    # (extract_outline と同一)。正常形の gid 判定は維持。 ---
    for gid in (99, -1, True):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop('glyf'))
            expect_code(
                f'glyf欠落+gid={gid!r} -> TH070 が先',
                lambda font=font, gid=gid:
                    mp.glyph_point_count(font, gid),
                mp.TH070, '必須テーブル glyf がない')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('glyf'))
        expect_code('glyf実体None+gid=-1 -> TH070 が先',
                    lambda: mp.glyph_point_count(font, -1),
                    mp.TH070, '必須テーブル glyf の実体が None')
    for gid in (3, -1, True, 1.0, '1'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(
                f'正常形 gid={gid!r} -> TH071 (維持)',
                lambda font=font, gid=gid:
                    mp.glyph_point_count(font, gid),
                mp.TH071, 'が範囲外')

    # --- 不要テーブルの欠落・実体 None の既存受理は維持 ---
    for tag in ('cmap', 'maxp', 'head', 'post', 'hmtx', 'loca'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag))
            check(f'{tag}欠落 -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    for tag in ('cmap', 'maxp', 'head', 'post', 'GSUB'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none(tag))
            check(f'{tag}実体None -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    for tag in ('cmap', 'post'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag), form='lazy')
            check(f'lazy {tag}欠落 -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
    # 空グリフは従来どおり 0 点で受理する。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H), ('A', 0x41, [])],
                      [1000, 1000], lsbs=[100, 200])
        font = TTFont(base, recalcBBoxes=False)
        check('空グリフ gid=2 -> 0点受理 (既存境界)',
              mp.glyph_point_count(font, 2) == 0)

    # --- WOFF 読込形の既存受理と同一境界 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        woff_font = TTFont(base, recalcBBoxes=False)
        woff_font.flavor = 'woff'
        woff = str(Path(td) / 'base.woff')
        woff_font.save(woff)
        for lazy in (False, True):
            label = 'lazy' if lazy else '実体化済み'
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            check(f'WOFF {label} 正常 -> 受理 (既存境界)',
                  mp.glyph_point_count(font, 1) == 4)
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            del font['glyf']
            expect_code(f'WOFF {label} glyf欠落 -> TH070',
                        lambda font=font:
                            mp.glyph_point_count(font, 1),
                        mp.TH070, '必須テーブル glyf がない')
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            font.tables['glyf'] = None
            expect_code(f'WOFF {label} glyf実体None -> TH070',
                        lambda font=font:
                            mp.glyph_point_count(font, 1),
                        mp.TH070, '必須テーブル glyf の実体が None')
            check(f'WOFF {label} glyf実体None 拒否で復活なし',
                  font.tables.get('glyf') is None)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} point_count (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap() or {}
        order = font.getGlyphOrder()
        gid = order.index(best[0x48])
        check(f'{label} point_count (H) 受理',
              mp.glyph_point_count(font, gid) > 0,
              f"(numGlyphs={len(order)})")
    # glyf を持たないカラー絵文字は未捕捉 KeyError でなく
    # TH070 (是正前はシステムフォント唯一の未捕捉例外)。
    if Path(NOTO_EMOJI).is_file():
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        expect_code('NotoColorEmoji (glyf無し) -> TH070',
                    lambda: mp.glyph_point_count(font, 1),
                    mp.TH070, '必須テーブル glyf がない')

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_H)],
                      [1000, 1000], lsbs=[100, 100])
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


if __name__ == '__main__':
    raise SystemExit(main())
