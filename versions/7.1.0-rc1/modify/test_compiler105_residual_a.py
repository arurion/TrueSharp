#!/usr/bin/env python3
"""compiler105 系統A: 直接 gid 入口の範囲外・非整数 gid 是正。

残FAIL「extract_outline の範囲外 gid 未捕捉 IndexError・
負 gid 受理」を是正した。実測 (是正前、3グリフ合成
フォント): extract_outline は gid=3・99・-4 で未捕捉
IndexError、gid=-1・-2・-3 は負添字で末尾側の別グリフ
(A・H・.notdef) を黙って返し、gid=True/False は H/
.notdef として受理、gid=1.0・'1'・None は未捕捉
TypeError となった。同形の直接 gid 入口も同じで、
extract_contours は委譲先で同形、resolve_glyph は
範囲外・負こそ既存 TH071 だったが True・1.0 をそのまま
戻り値として返し '1' は未捕捉 TypeError、
glyph_point_count は範囲外で未捕捉 IndexError、負 gid
で末尾グリフの点数を黙って返し、bool 受理・float/str/
None は未捕捉 TypeError だった。未知版 OS/2 の生バイト
保持と cmap.tables=None 等の cmap 実体構造不正は意味が
定まる保持形・別項目のため今回の対象にしていない
(残FAILとして維持)。

是正は、直接 gid を受ける全入口 (extract_outline・
extract_contours・resolve_glyph・glyph_point_count) で
非整数 (bool 含む)・負・グリフ数以上の gid を、仕様
5.7.3-5「gid は 0 <= gid < maxp.numGlyphs、範囲外は
TH071」の既存コード TH071 (GlyphMappingNotFound、新規
診断なし。config.glyphs・GlyphProgram の gid 判定と
同形) とすることである。範囲の分母は索引に使う導出
グリフ順の長さであり (resolve_glyph の従来判定と同一)、
extract_outline の maxp 欠落・cmap 欠落・WOFF 読込形の
既存受理は維持する。診断優先順は extract_outline では
生 post・glyf 欠落 TH070 が先で、グリフ順導出後に gid
を判定する。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜104 と一致)。システム
フォントの誤拒否0確認は報告参照。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import enum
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


class Gid(enum.IntEnum):
    H = 1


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
    bad_gids = (3, 99, -1, -2, -3, -4)

    # --- extract_outline: 範囲外・負 gid は TH071 ---
    # (是正前は未捕捉 IndexError、-1〜-3 は別グリフを
    # 黙って返した)
    for form in forms:
        for gid in bad_gids:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, form=form)
                expect_code(
                    f'extract gid={gid} {form_label[form]} -> TH071',
                    lambda font=font, gid=gid:
                        gen.extract_outline(font, gid),
                    mp.TH071, f'gid={gid!r} が範囲外')
    # 非整数 gid (bool・float・str・None・tuple・list)。
    for gid in (True, False, 1.0, 2.5, '1', None, (1,), [1]):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(
                f'extract gid={gid!r} -> TH071',
                lambda font=font, gid=gid:
                    gen.extract_outline(font, gid),
                mp.TH071, 'が範囲外')
    # 境界の正常 gid は従来どおり受理し、指すグリフが正しい。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        check('extract gid=0 (.notdef) 受理',
              len(gen.extract_outline(font, 0)[0]) == 2)
        check('extract gid=1 (H) 受理・輪郭一致',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('extract gid=2 (A、末尾) 受理・輪郭一致',
              gen.extract_outline(font, 2)[0] == RECT_A)
        check('extract gid=IntEnum(1) 受理 (int 派生の既存受理)',
              gen.extract_outline(font, Gid.H)[0] == RECT_H)

    # --- extract_contours (委譲先と同判定) ---
    for gid in (3, -1, True, 1.0, '1', None):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(
                f'extract_contours gid={gid!r} -> TH071',
                lambda font=font, gid=gid:
                    gen.extract_contours(font, gid),
                mp.TH071, 'が範囲外')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        check('extract_contours gid=1 受理・輪郭一致',
              gen.extract_contours(font, 1) == RECT_H)

    # --- resolve_glyph: 非整数も範囲外・負と同じ TH071 ---
    # (是正前は True・1.0 がそのまま返り、'1' は未捕捉
    # TypeError。範囲外・負は従来から TH071)
    for gid in (3, 99, -1, True, False, 1.0, '1'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(
                f'resolve_glyph gid={gid!r} -> TH071',
                lambda font=font, gid=gid:
                    mp.resolve_glyph(font, gid=gid),
                mp.TH071, 'が範囲外')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        check('resolve_glyph gid=0・2 受理',
              mp.resolve_glyph(font, gid=0) == 0
              and mp.resolve_glyph(font, gid=2) == 2)
        check('resolve_glyph gid=1+name=H 一致受理',
              mp.resolve_glyph(font, gid=1, name='H') == 1)
        expect_code('resolve_glyph gid=1+name=A 不一致 -> TH072 (維持)',
                    lambda: mp.resolve_glyph(font, gid=1, name='A'),
                    mp.TH072, '不一致')
        expect_code('resolve_glyph gid=None (指定空) -> TH071 (維持)',
                    lambda: mp.resolve_glyph(font, gid=None),
                    mp.TH071, 'グリフ指定が空')

    # --- glyph_point_count: 同じ TH071 ---
    for gid in (3, -1, True, False, 1.0, '1', None):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td)
            expect_code(
                f'glyph_point_count gid={gid!r} -> TH071',
                lambda font=font, gid=gid:
                    mp.glyph_point_count(font, gid),
                mp.TH071, 'が範囲外')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        check('glyph_point_count gid=0・1・2 受理 (8・4・4点)',
              mp.glyph_point_count(font, 0) == 8
              and mp.glyph_point_count(font, 1) == 4
              and mp.glyph_point_count(font, 2) == 4)

    # --- 診断優先順と既存受理境界 ---
    # glyf 欠落・実体 None の TH070 (compiler104) が gid
    # 判定より先。不要テーブル欠落の既存受理は維持し、
    # その場合も gid 判定は効く。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('glyf'))
        expect_code('glyf欠落+gid=99 -> extract は TH070 が先',
                    lambda: gen.extract_outline(font, 99),
                    mp.TH070, '必須テーブル glyf がない')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('glyf'))
        expect_code('glyf実体None+gid=-1 -> extract は TH070 が先',
                    lambda: gen.extract_outline(font, -1),
                    mp.TH070, '必須テーブル glyf の実体が None')
    for tag in ('cmap', 'maxp', 'head', 'post'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag))
            check(f'{tag}欠落 -> extract gid=1 受理 (既存境界)',
                  gen.extract_outline(font, 1)[0] == RECT_H)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, drop(tag))
            expect_code(f'{tag}欠落+gid=99 -> extract TH071',
                        lambda font=font:
                            gen.extract_outline(font, 99),
                        mp.TH071, 'が範囲外')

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
            check(f'WOFF {label} -> extract gid=1 受理 (既存境界)',
                  gen.extract_outline(font, 1)[0] == RECT_H)
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            expect_code(f'WOFF {label} -> extract gid=3 TH071',
                        lambda font=font:
                            gen.extract_outline(font, 3),
                        mp.TH071, 'が範囲外')
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            expect_code(f'WOFF {label} -> extract gid=-1 TH071',
                        lambda font=font:
                            gen.extract_outline(font, -1),
                        mp.TH071, 'が範囲外')

    # --- 実フォント (誤拒否なし・境界 gid) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} extract 境界 gid (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap() or {}
        order = font.getGlyphOrder()
        gid = order.index(best[0x48])
        check(f'{label} extract (H)・resolve・point_count 受理',
              len(gen.extract_outline(font, gid)[0]) > 0
              and mp.resolve_glyph(font, gid=gid) == gid
              and mp.glyph_point_count(font, gid) > 0,
              f"(numGlyphs={len(order)})")
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        expect_code(f'{label} extract gid=グリフ数 -> TH071',
                    lambda font=font, n=len(order):
                        gen.extract_outline(font, n),
                    mp.TH071, 'が範囲外')
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        expect_code(f'{label} extract gid=-1 -> TH071',
                    lambda font=font:
                        gen.extract_outline(font, -1),
                    mp.TH071, 'が範囲外')
    # glyf を持たないカラー絵文字は gid 判定より前に
    # compiler104 の TH070 (優先順の維持)。
    if Path(NOTO_EMOJI).is_file():
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        expect_code('NotoColorEmoji (glyf無し) gid=-1 -> TH070 が先',
                    lambda: gen.extract_outline(font, -1),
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
