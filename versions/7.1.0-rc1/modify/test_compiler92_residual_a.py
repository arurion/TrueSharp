#!/usr/bin/env python3
"""compiler92 系統A: glyf.glyphOrder 一時属性不整合の是正。

compiler78 は font.glyphOrder キャッシュと post.glyphOrder
一時属性、compiler79 は逆引きキャッシュの陳腐化を閉じたが、
glyf テーブル自身の glyphOrder 一時属性は未判定だった。
fontTools は glyf 展開時にこの属性を証明済みグリフ順と
同一に置き、保存時はこの属性の順に glyf 辞書を引いて
輪郭を書く (属性が無ければ証明済み順で補う)。実測
(是正前、3グリフ合成フォント全テーブル実体化の構築形・
reader 残存形とも): 入替え・重複名の形は plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し保存・再読込で輪郭が
別グリフのものへ黙って化け、切断形は末尾グリフが落ちた
壊れた出力となり再入力で loca 長不整合の TH070 になり、
辞書に無い名・余分な名・文字列・None は保存時に未捕捉
KeyError/TypeError となった。

是正は _check_glyf_glyph_order を open_input・plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口で構造診断の後・実態超過
TH063 より前に呼び、実体化済み glyf の glyphOrder 属性が
存在して証明済みグリフ順と完全一致しない形を既存コード
TH070 (新規診断なし) で部分変更前に止めることである。
属性が無い形・一致する tuple 形・setGlyphOrder で順を
変えた形 (fontTools が glyf 側も同期する)・未実体化の
lazy 入力・extract_outline・cap_height_ref の対象限定
受理は既存受理として維持する (グリフ順に無い余分な
glyf 辞書項目は当時既存受理だったが compiler93 で
TH070 となり、下の期待も追随した)。正常入力の生成バイトは不変
(合成入力 673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜91 と一致)。システムの
glyf フォント1,844件は全件 glyf.glyphOrder が証明済み順
と一致し本判定を通り誤拒否0件 (報告参照)。失敗は FAIL
明示・非0終了。GA・凍結・完了宣言ではない。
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
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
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

    def set_glyf_order(value):
        return lambda f: setattr(f['glyf'], 'glyphOrder', value)

    # --- glyf.glyphOrder 不整合は直接全入口で TH070 ---
    bad_forms = (
        ('入替え', set_glyf_order(['A', 'H', '.notdef']),
         "gid=0 で 'A' != '.notdef'"),
        ('重複名', set_glyf_order(['.notdef', 'H', 'H']),
         "gid=2 で 'H' != 'A'"),
        ('切断', set_glyf_order(['.notdef', 'H']),
         '件数 2 != 3'),
        ('余分な名', set_glyf_order(
            ['.notdef', 'H', 'A', 'EXTRA']), '件数 4 != 3'),
        ('辞書に無い名', set_glyf_order(['X', 'Y', 'Z']),
         "gid=0 で 'X' != '.notdef'"),
        ('空列', set_glyf_order([]), '件数 0 != 3'),
        ('None', set_glyf_order(None), 'グリフ名の列でなく'),
        ('文字列', set_glyf_order('abc'), 'グリフ名の列でなく'),
        ('非文字列要素', set_glyf_order(['.notdef', 'H', 3]),
         'グリフ名の列でなく'),
        ('辞書', set_glyf_order({'.notdef': 0}),
         'グリフ名の列でなく'),
    )
    for label, mutate, needle in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'glyf.glyphOrder {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'glyf.glyphOrder', needle)
    # apply_modify は部分変更前に止まり集合・順・属性を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[0][1])
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('glyf.glyphOrder 入替え -> apply_modify '
                     'TH070 (部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'glyf.glyphOrder')
        check('apply_modify 拒否でテーブル集合・グリフ順・'
              'glyf.glyphOrder 不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font['glyf'].glyphOrder == ['A', 'H', '.notdef'])
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[0][1], constructed=False)
        expect_th070('glyf.glyphOrder 入替え reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'glyf.glyphOrder')
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needle in (bad_forms[0], bad_forms[2],
                                      bad_forms[6]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'glyf.glyphOrder {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'glyf.glyphOrder', needle)
    # 既存構造診断 (輪郭数-2) が本判定より先に立つ。
    def contour_and_order(font):
        glyph = font['glyf'].glyphs['H']
        glyph.expand(font['glyf'])
        glyph.numberOfContours = -2
        font['glyf'].glyphOrder = ['A', 'H', '.notdef']
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, contour_and_order)
        expect_th070('輪郭数-2 + glyf.glyphOrder 入替え '
                     '-> make_plan は輪郭数診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     '輪郭数 -2')

    # --- 正常形・既存受理は維持 (直接全入口) ---
    normal_forms = (
        ('一致 list', lambda f: None),
        ('一致 tuple',
         set_glyf_order(('.notdef', 'H', 'A'))),
        ('属性なし',
         lambda f: delattr(f['glyf'], 'glyphOrder')),
        ('setGlyphOrder 同順',
         lambda f: f.setGlyphOrder(['.notdef', 'H', 'A'])),
    )
    # 余分な glyf 辞書項目は compiler93 で TH070。
    for entry_label, entry in direct_entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, lambda f: f['glyf'].glyphs.__setitem__(
                    'X', f['glyf'].glyphs['H']))
            expect_th070(
                f'余分な glyf 辞書項目 構築形 -> {entry_label} '
                'TH070 (compiler93)',
                lambda font=font, entry=entry: entry(font),
                'glyf.glyphs', "'X'")
    for label, mutate in normal_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                try:
                    entry(font)    # apply_modify は None を返す
                    accepted = True
                except Exception:
                    accepted = False
                check(f'正常形 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # 未実体化 lazy 入力は本判定で glyf を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        mp._check_glyf_glyph_order(font)
        check('lazy 未実体化 -> 本判定受理・glyf 未実体化のまま',
              'glyf' not in font.tables)
    # stub 形: 一致は受理、不一致は TH070、順未証明は委譲。
    check('stub 一致 -> 本判定受理',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphOrder=['.notdef', 'H'])},
              glyphOrder=['.notdef', 'H'])) is None)
    expect_th070('stub 不一致 -> 本判定 TH070',
                 lambda: mp._check_glyf_glyph_order(
                     SimpleNamespace(
                         tables={'glyf': SimpleNamespace(
                             glyphOrder=['H', '.notdef'])},
                         glyphOrder=['.notdef', 'H'])),
                 'glyf.glyphOrder')
    check('stub 順未証明 -> 本判定は既存判定へ委譲 (受理)',
          mp._check_glyf_glyph_order(SimpleNamespace(
              tables={'glyf': SimpleNamespace(
                  glyphOrder=['H', '.notdef'])})) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[0][1])
        check('glyf.glyphOrder 入替え -> extract 受理 '
              '(既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('glyf.glyphOrder 入替え -> cap_height_ref 受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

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
        _order = font.getGlyphOrder()
        _glyf = font['glyf']
        mp._check_glyf_glyph_order(font)
        check(f'{label} glyf.glyphOrder 本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        # ハッシュ固定用の合成入力は compiler83〜91 と同じ形
        # (H・A とも同一矩形・lsb 100) で作る。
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


if __name__ == "__main__":
    raise SystemExit(main())
