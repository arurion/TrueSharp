#!/usr/bin/env python3
"""compiler94 系統A: post 形式3.0 の内部名不整合の是正。

形式3.0 はグリフ名を持たず、保存・再読込では Unicode
cmap の最小コードから名前が再導出される。compiler90 は
形式1.0・4.0・2.0 の宣言形式で表せない構築形・形式変更形
を TH070 としたが、形式3.0 の内部名は「形式の意味どおり
捨てられる」として残FAILだった。実測 (是正前、3グリフ
合成フォントの構築形・reader 残存の形式変更形・生形式
3.0 へ手で置いたキャッシュ形とも): 内部名 foo・H/A
入替え・.notdef 以外の gid0 名・cmap 最小コードと合わ
ない名 (Alpha のみ対応する H 等)・Unicode 対応の無い
グリフのカスタム名・256文字名は plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口を受理し、保存・再読込で再導出名 (H・A・.notdef・
Alpha・glyphNNNNN 等) へ黙って化けた。

是正は _check_post_content へ、証明済みグリフ順
(キャッシュ、無ければ post.glyphOrder 一時属性、生形式
3.0 では手で置かれたキャッシュ) が cmap からの再導出名列
(fontTools の _getGlyphNamesFromCmap と同一規則: AGL 名・
uniXXXX・uXXXXX、対応なしは glyphNNNNN、gid0 は
.notdef、同名の後方は .alt 連番。gid0 への対応と形式14
UVS は寄与しない) と一致することの判定を既存コード
TH070 (新規診断なし) で加えることである。cmap は実体化
せず、生・未展開・辞書の各形から最小コードだけを集める。
順未導出の正常な一時状態 (post.glyphOrder=None・生形式
3.0 でキャッシュ無し)、再導出名と一致する内部名の
形式3.0 への変更形 (正規の形式3.0 と区別できず名前も
保持される)、cmap の形・参照先が証明できない形
(compiler80 の cmap 検査へ委譲)、extract_outline・
cap_height_ref の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜93
と一致)。システムフォント1,849ファイル (glyf 持ち
1,844件・形式2.0 が1,843件・形式3.0 が1件 NotoMono・
glyf 無し1件・TTC 4件は読込対象外) は実体化済み post
で本判定を通り誤拒否0件 (報告参照)。失敗は FAIL 明示・
非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables._c_m_a_p import (  # noqa: E402
    cmap_format_14)

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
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


def rename(font, old, new):
    font.glyphOrder = [new if name == old else name
                       for name in font.glyphOrder]
    if hasattr(font['glyf'], 'glyphOrder'):
        font['glyf'].glyphOrder = list(font.glyphOrder)
    font['glyf'].glyphs[new] = font['glyf'].glyphs.pop(old)
    font['hmtx'].metrics[new] = font['hmtx'].metrics.pop(old)
    for subtable in font['cmap'].tables:
        for code, name in list(subtable.cmap.items()):
            if name == old:
                subtable.cmap[code] = new
    if hasattr(font, '_reverseGlyphOrderDict'):
        del font._reverseGlyphOrderDict


def set_fmt3(font):
    font['post'].formatType = 3.0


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

    # --- 形式3.0 内部名不整合は直接全入口で TH070 ---
    def foo(font):
        rename(font, 'H', 'foo')
        set_fmt3(font)

    def gid0_foo(font):
        rename(font, '.notdef', 'foo')
        set_fmt3(font)

    def swap(font):
        rename(font, 'H', 'tmp')
        rename(font, 'A', 'H')
        rename(font, 'tmp', 'A')
        set_fmt3(font)

    def alpha_only(font):
        for subtable in font['cmap'].tables:
            del subtable.cmap[0x48]
            subtable.cmap[0x391] = 'H'
        set_fmt3(font)

    def unreachable_foo(font):
        rename(font, 'H', 'foo')
        for subtable in font['cmap'].tables:
            del subtable.cmap[0x48]
        set_fmt3(font)

    def long_name(font):
        rename(font, 'A', 'x' * 256)
        set_fmt3(font)

    def non_latin1(font):
        rename(font, 'H', 'あ')
        set_fmt3(font)

    def swash(font):
        rename(font, 'A', 'A.swash')
        set_fmt3(font)

    def uni_name(font):
        rename(font, 'H', 'uni0048')
        set_fmt3(font)

    def glyph_wrong_gid(font):
        rename(font, 'H', 'glyph00002')
        set_fmt3(font)

    def alt_missing(font):
        rename(font, 'H', 'tmp')
        rename(font, 'A', 'foo')
        rename(font, 'tmp', 'A')
        font['cmap'].tables[0].cmap = {0x41: 'A'}
        font['cmap'].tables[1].cmap = {0x41: 'foo'}
        set_fmt3(font)

    def symbol(font):
        for subtable in font['cmap'].tables:
            _cmap = subtable.cmap    # 展開してから置き換える
            subtable.platformID = 3
            subtable.platEncID = 0
            subtable.cmap = {0xF048: 'H', 0xF041: 'A'}
        set_fmt3(font)

    def mac_only(font):
        for subtable in font['cmap'].tables:
            subtable.platformID = 1
            subtable.platEncID = 0
        set_fmt3(font)

    def empty_cmap(font):
        for subtable in font['cmap'].tables:
            subtable.cmap.clear()
        set_fmt3(font)

    def temp_bad(font):
        set_fmt3(font)
        del font.glyphOrder
        font['post'].glyphOrder = ['.notdef', 'foo', 'A']

    bad_forms = (
        ('内部名 foo', foo, ("'foo'", "'H'")),
        ('gid0 foo', gid0_foo, ("gid=0", "'.notdef'")),
        ('H/A 入替え', swap, ("gid=1", "'A'", "'H'")),
        ('H が Alpha のみ対応', alpha_only, ("'H'", "'Alpha'")),
        ('対応なし foo', unreachable_foo,
         ("'foo'", "'glyph00001'")),
        ('256文字名', long_name, ("'xxx", "'A'")),
        ('latin-1外名', non_latin1, ("'あ'", "'H'")),
        ('A.swash', swash, ("'A.swash'", "'A'")),
        ('uni0048', uni_name, ("'uni0048'", "'H'")),
        ('glyph00002 (gid違い)', glyph_wrong_gid,
         ("'glyph00002'", "'H'")),
        ('.alt 欠落 foo', alt_missing, ("'foo'", "'A.alt1'")),
        ('symbol cmap', symbol, ("'H'", "'uniF048'")),
        ('Mac cmap のみ', mac_only, ("'H'", "'glyph00001'")),
        ('空 cmap', empty_cmap, ("'H'", "'glyph00001'")),
        ('一時属性 foo', temp_bad, ("'foo'", "'H'")),
    )
    for label, mutate, needles in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'形式3.0 内部名不整合 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'post 形式3.0', '再導出', *needles)
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, foo)
        before_keys = set(font.keys())
        before_order = list(font.glyphOrder)
        expect_th070('形式3.0 内部名 foo -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'post 形式3.0', "'foo'")
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.glyphOrder) == before_order)
    # reader が残る形式変更形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, foo, constructed=False)
        expect_th070('形式3.0 内部名 foo reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'post 形式3.0', "'foo'")
    # cmap 未実体化 (生 cmap) で順だけ長い名の形 (compiler78
    # の既存受理) も同一境界。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        font['post'].formatType = 3.0
        font.glyphOrder = ['.notdef', 'H', 'x' * 256]
        expect_th070('形式3.0 256文字内部名 cmap未実体化 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'post 形式3.0', "'A'")
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needles in (bad_forms[0], bad_forms[3],
                                       bad_forms[10]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'形式3.0 内部名不整合 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'post 形式3.0', *needles)
    # 生形式3.0: キャッシュ無しは再導出名そのもの、一致
    # キャッシュは受理、不整合キャッシュは TH070。いずれも
    # 本判定では cmap・post を実体化しない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_fmt3)
        path = str(Path(td) / 'fmt3.ttf')
        font.save(path)
        lazy = TTFont(path, lazy=True, recalcBBoxes=False)
        mp._check_post_content(lazy)
        check('生形式3.0 キャッシュ無し -> 本判定受理・'
              '未実体化のまま', lazy.tables == {})
        lazy.glyphOrder = ['.notdef', 'H', 'A']
        mp._check_post_content(lazy)
        check('生形式3.0 一致キャッシュ -> 本判定受理・'
              '未実体化のまま', lazy.tables == {})
        lazy.glyphOrder = ['.notdef', 'foo', 'bar']
        expect_th070('生形式3.0 不整合キャッシュ '
                     '-> 本判定 TH070',
                     lambda: mp._check_post_content(lazy),
                     'post 形式3.0', "'foo'")
        check('生形式3.0 不整合キャッシュ拒否でも未実体化',
              lazy.tables == {})
        expect_th070('生形式3.0 不整合キャッシュ '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(lazy, mp.ModifyConfig(),
                                          mp.Payload()),
                     'post 形式3.0', "'foo'")
        # ファイル入口の正規形式3.0 は従来どおり受理・保持。
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(path, out, mp.ModifyConfig(), mp.Payload())
        saved = TTFont(out, recalcBBoxes=False)
        check('ファイル形式3.0 -> modify_file 受理・保持',
              saved['post'].formatType == 3.0
              and saved.getGlyphOrder() == ['.notdef', 'H', 'A'])
    # 既存構造診断が本判定より先に立つ (cmap 参照先欠落・
    # glyphOrder 重複は再導出を証明できない形として委譲)。
    def cmap_missing(font):
        foo(font)
        font['cmap'].tables[0].cmap[0x48] = 'ZZZ'
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, cmap_missing)
        expect_th070('cmap 参照先欠落 + 内部名 foo '
                     '-> make_plan は cmap 診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'cmap', "'ZZZ'")
    def dup_order(font):
        set_fmt3(font)
        font.glyphOrder = ['.notdef', 'H', 'H']
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, dup_order)
        expect_th070('glyphOrder 重複 + 形式3.0 '
                     '-> make_plan は重複診断が先',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'glyphOrder', '重複')
    # stub 形は順・cmap が証明できないため判定しない。
    check('stub 形式3.0 (順なし) -> 本判定受理',
          mp._check_post_content(
              {'post': SimpleNamespace(formatType=3.0)}) is None)
    check('stub 形式3.0 一時属性列 (maxp/cmapなし) '
          '-> 本判定受理',
          mp._check_post_content(
              {'post': SimpleNamespace(
                  formatType=3.0,
                  glyphOrder=['.notdef', 'foo'])}) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, foo)
        check('形式3.0 内部名 foo -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('形式3.0 内部名 foo -> cap_height_ref 受理 '
              '(既存境界)', gen.cap_height_ref(font) == 1400)

    # --- 正常形・既存受理は維持 (直接全入口) ---
    def alpha_ok(font):
        rename(font, 'H', 'Alpha')
        for subtable in font['cmap'].tables:
            del subtable.cmap[0x48]
            subtable.cmap[0x391] = 'Alpha'
        set_fmt3(font)

    def h_also_alpha(font):
        for subtable in font['cmap'].tables:
            subtable.cmap[0x391] = 'H'
        set_fmt3(font)

    def unreachable_ok(font):
        rename(font, 'H', 'glyph00001')
        for subtable in font['cmap'].tables:
            del subtable.cmap[0x48]
        set_fmt3(font)

    def uni_ok(font):
        rename(font, 'H', 'uniE001')
        for subtable in font['cmap'].tables:
            subtable.cmap = {0xE001: 'uniE001', 0x41: 'A'}
        set_fmt3(font)

    def u_ok(font):
        rename(font, 'H', 'u1F600')
        font['cmap'].tables[0].cmap = {0x41: 'A'}
        font['cmap'].tables[1].cmap = {0x1F600: 'u1F600',
                                        0x41: 'A'}
        set_fmt3(font)

    def alt_ok(font):
        rename(font, 'H', 'tmp')
        rename(font, 'A', 'A.alt1')
        rename(font, 'tmp', 'A')
        font['cmap'].tables[0].cmap = {0x41: 'A'}
        font['cmap'].tables[1].cmap = {0x41: 'A.alt1'}
        set_fmt3(font)

    def gid0_code(font):
        for subtable in font['cmap'].tables:
            subtable.cmap[0x42] = '.notdef'
        set_fmt3(font)

    def uvs_extra(font):
        set_fmt3(font)
        subtable = cmap_format_14(14)
        subtable.platformID = 0
        subtable.platEncID = 5
        subtable.language = None
        subtable.data = b''
        subtable.cmap = {}
        subtable.uvsDict = {0xFE00: [(0x48, 'A')]}
        font['cmap'].tables.append(subtable)

    def mac_extra(font):
        set_fmt3(font)
        subtable = font['cmap'].tables[1]
        _cmap = subtable.cmap    # 展開してから置き換える
        subtable.platformID = 1
        subtable.platEncID = 0
        subtable.cmap = {0x48: 'A', 0x41: 'H'}

    def temp_list_ok(font):
        set_fmt3(font)
        del font.glyphOrder
        font['post'].glyphOrder = ['.notdef', 'H', 'A']

    normal_forms = (
        ('H/A 一致', set_fmt3),
        ('Alpha 一致', alpha_ok),
        ('H に Alpha コード併記 (最小は H)', h_also_alpha),
        ('対応なし glyph00001', unreachable_ok),
        ('uniE001 一致', uni_ok),
        ('u1F600 一致', u_ok),
        ('A/A.alt1 一致', alt_ok),
        ('gid0 へのコード併記', gid0_code),
        ('形式14 UVS 併記', uvs_extra),
        ('Mac サブテーブル併記', mac_extra),
        ('一時属性列一致', temp_list_ok),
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
                check(f'正常形式3.0 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    # 順未導出の一時状態 (post のみ実体化) は再導出名で受理。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, recalcBBoxes=False)
        font['post'].formatType = 3.0
        font['post'].glyphOrder = None
        cfg, payload = mp.ModifyConfig(), mp.Payload()
        plan2 = mp.make_plan(font, cfg, payload)
        mp.apply_modify(font, cfg, payload, plan2)
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        saved = TTFont(out, recalcBBoxes=False)
        check('形式3.0 一時属性 None -> 受理・再導出名で保持',
              saved.getGlyphOrder() == ['.notdef', 'H', 'A']
              and saved.getBestCmap() == {0x41: 'A', 0x48: 'H'})

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('NotoMono (形式3.0)', NOTO_MONO),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        _post = font['post']
        mp._check_post_content(font)
        check(f'{label} post 本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(formatType={_post.formatType}, "
              f"numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        # ハッシュ固定用の合成入力は compiler83〜93 と同じ形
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
