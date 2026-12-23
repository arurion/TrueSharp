#!/usr/bin/env python3
"""compiler104 系統A: 対象限定入口の cmap・glyf 欠落是正。

残FAIL「cap_height_ref の cmap・glyf 欠落・実体 None 時と
extract_outline の glyf 欠落・実体 None 時の未捕捉
KeyError (対象限定入口)」を是正した。実測 (是正前、
3グリフ合成フォントの構築形・reader 残存形・lazy 形と
WOFF 読込形): extract_outline は glyf 欠落・実体 None で
未捕捉 KeyError、cap_height_ref は cmap・glyf 欠落・
実体 None と、head.yMax フォールバック時の head 欠落・
実体 None で未捕捉 KeyError となった。reader が残る
実体 None 形では生バイト列から黙って復活して受理され、
実体化の有無で結果が変わっていた。未知版 OS/2 の
生バイト保持は意味が定まる保持形のため既存受理を維持し、
今回の対象にしていない。

是正は _require_table を新設し (全入口の必須テーブル判定
と同一文面・既存コード TH070、新規診断なし)、対象限定
入口が結果の決定に必要なテーブルだけを要求すること
である。extract_outline は glyf、cap_height_ref は cmap
と H が写る場合の glyf、フォールバック時の head を要求
する。不要なテーブルの欠落・実体 None (extract_outline
の cmap 欠落、H 不在時の glyf、H の輪郭が読める場合の
head、任意テーブル実体 None) と WOFF 読込形・lazy
未実体化・stub 辞書形の既存受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜
103 と一致)。システムフォントの誤拒否0確認は報告参照。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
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


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except gen.GenerateError as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate, form='constructed'):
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


def clear_cmap(font):
    for sub in font['cmap'].tables:
        sub.cmap = {}


def main() -> int:
    forms = ('constructed', 'reader', 'lazy')
    form_label = {'constructed': '構築形', 'reader': 'reader残存形',
                  'lazy': 'lazy形'}

    # --- 必要なテーブルの欠落・実体 None は TH070 ---
    # (是正前は未捕捉 KeyError、reader 残存の実体 None は
    # 生バイト列から黙って復活して受理された)
    for form in forms:
        for tag, entry_label, entry in (
                ('glyf', 'extract', lambda f: gen.extract_outline(f, 1)),
                ('cmap', 'cap', gen.cap_height_ref),
                ('glyf', 'cap', gen.cap_height_ref)):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, drop(tag), form)
                expect_th070(
                    f'{tag}欠落 {form_label[form]} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'必須テーブル {tag} がない')
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, entity_none(tag), form)
                expect_th070(
                    f'{tag}実体None {form_label[form]} -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'必須テーブル {tag} の実体が None')
                check(f'{tag}実体None {form_label[form]} -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables[tag] is None)
    # head はフォールバック時に必要 (H 不在・H 空輪郭)。
    for form in ('constructed', 'reader'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: (clear_cmap(f), drop('head')(f)), form)
            expect_th070(
                f'H不在+head欠落 {form_label[form]} -> cap TH070',
                lambda font=font: gen.cap_height_ref(font),
                '必須テーブル head がない')
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: (clear_cmap(f),
                               entity_none('head')(f)), form)
            expect_th070(
                f'H不在+head実体None {form_label[form]} -> cap TH070',
                lambda font=font: gen.cap_height_ref(font),
                '必須テーブル head の実体が None')
            check(f'H不在+head実体None {form_label[form]} -> '
                  'cap 拒否で復活なし', font.tables['head'] is None)
    with tempfile.TemporaryDirectory() as td:
        def empty_h_no_head(font):
            font['glyf']['H'].numberOfContours = 0
            del font['head']
        font = make_font(td, empty_h_no_head)
        expect_th070('H空輪郭+head欠落 -> cap TH070',
                     lambda: gen.cap_height_ref(font),
                     '必須テーブル head がない')
    # 複合形の優先順: cap は cmap -> glyf -> head の決定順。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('cmap', 'glyf'))
        expect_th070('cmap+glyf欠落 -> cap は cmap 文面',
                     lambda: gen.cap_height_ref(font),
                     '必須テーブル cmap がない')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('glyf', 'head'))
        expect_th070('glyf+head欠落 (H写像あり) -> cap は glyf 文面',
                     lambda: gen.cap_height_ref(font),
                     '必須テーブル glyf がない')

    # --- 不要なテーブルの欠落・実体 None は既存受理を維持 ---
    for form in forms:
        for mutate, label in ((drop('cmap'), 'cmap欠落'),
                              (entity_none('cmap'), 'cmap実体None')):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate, form)
                check(f'{label} {form_label[form]} -> extract 受理 '
                      '(既存境界)',
                      gen.extract_outline(font, 1)[0] == RECT_H)
    for tag in ('head', 'post', 'maxp', 'hmtx', 'loca'):
        for mutate, label in ((drop(tag), f'{tag}欠落'),
                              (entity_none(tag), f'{tag}実体None')):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                check(f'{label} -> extract 受理 (既存境界)',
                      gen.extract_outline(font, 1)[0] == RECT_H)
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                check(f'{label} -> cap 受理 (既存境界)',
                      gen.cap_height_ref(font) == 1400)
    # H 不在時は glyf 不要、任意テーブル実体 None は対象外。
    for mutate, label in ((drop('glyf'), 'glyf欠落'),
                          (entity_none('glyf'), 'glyf実体None')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f, m=mutate: (clear_cmap(f), m(f)))
            check(f'H不在+{label} -> cap は head.yMax 受理 (既存境界)',
                  gen.cap_height_ref(font) == 1400)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('GSUB'))
        check('GSUB実体None -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('GSUB実体None -> cap 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    # 正常形・lazy 未実体化 (本判定で実体化しない)。
    for form in forms:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, lambda f: None, form)
            check(f'正常形 {form_label[form]} -> extract・cap 受理',
                  gen.extract_outline(font, 1)[0] == RECT_H
                  and gen.cap_height_ref(font) == 1400)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: None, 'lazy')
        gen._require_table(font, 'cmap')
        gen._require_table(font, 'glyf')
        gen._require_table(font, 'head')
        check('lazy 未実体化 -> 本判定受理・未実体化のまま',
              all(tag not in font.tables
                  for tag in ('cmap', 'glyf', 'head')))
    # stub 形: 辞書形は値 None が存在を表す既存境界を維持。
    check('stub 辞書形 cmap値None -> 本判定受理 (維持)',
          gen._require_table({'cmap': None}, 'cmap') is None)
    expect_th070('stub tables形 cmap実体None -> 本判定 TH070',
                 lambda: gen._require_table(
                     SimpleNamespace(tables={'cmap': None}), 'cmap'),
                 '必須テーブル cmap の実体が None')
    expect_th070('stub tables形 glyf欠落 -> 本判定 TH070',
                 lambda: gen._require_table(
                     SimpleNamespace(tables={}), 'glyf'),
                 '必須テーブル glyf がない')

    # --- WOFF 読込形の既存受理と同一境界 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        woff_font = TTFont(base, recalcBBoxes=False)
        woff_font.flavor = 'woff'
        woff = str(Path(td) / 'base.woff')
        woff_font.save(woff)

        def make_woff(mutate, lazy=False):
            font = TTFont(woff, lazy=lazy, recalcBBoxes=False)
            if not lazy:
                _order = font.getGlyphOrder()
                for tag in list(font.keys()):
                    _table = font[tag]
            mutate(font)
            return font

        for lazy in (False, True):
            label = 'lazy' if lazy else '実体化済み'
            font = make_woff(lambda f: None, lazy)
            check(f'WOFF正常形 {label} -> extract・cap 受理 '
                  '(既存境界)',
                  gen.extract_outline(font, 1)[0] == RECT_H
                  and gen.cap_height_ref(font) == 1400)
            font = make_woff(drop('cmap'), lazy)
            check(f'WOFF cmap欠落 {label} -> extract 受理 (既存境界)',
                  gen.extract_outline(font, 1)[0] == RECT_H)
            font = make_woff(drop('cmap'), lazy)
            expect_th070(f'WOFF cmap欠落 {label} -> cap TH070',
                         lambda font=font: gen.cap_height_ref(font),
                         '必須テーブル cmap がない')
            font = make_woff(drop('glyf'), lazy)
            expect_th070(f'WOFF glyf欠落 {label} -> extract TH070',
                         lambda font=font: gen.extract_outline(font, 1),
                         '必須テーブル glyf がない')
            font = make_woff(entity_none('glyf'), lazy)
            expect_th070(f'WOFF glyf実体None {label} -> cap TH070',
                         lambda font=font: gen.cap_height_ref(font),
                         '必須テーブル glyf の実体が None')

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} extract・cap (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap() or {}
        order = font.getGlyphOrder()
        gid = order.index(best[0x48])
        check(f'{label} extract (H)・cap 受理',
              len(gen.extract_outline(font, gid)[0]) > 0
              and gen.cap_height_ref(font) > 0,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    # glyf を持たないカラー絵文字は extract が従来の未捕捉
    # KeyError でなく TH070、cap は H 不在フォールバック受理。
    if Path(NOTO_EMOJI).is_file():
        font = TTFont(NOTO_EMOJI, lazy=True, recalcBBoxes=False)
        expect_th070('NotoColorEmoji (glyf無し) -> extract TH070',
                     lambda: gen.extract_outline(font, 1),
                     '必須テーブル glyf がない')
        check('NotoColorEmoji -> cap は head.yMax 受理 (既存境界)',
              gen.cap_height_ref(font) > 0)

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
