#!/usr/bin/env python3
"""compiler91 系統A: 直接 TTFont の容器宣言不整合の是正。

ファイル経路 (open_input) は WOFF/WOFF2・TTC・CFF (OTTO)・
未知 sfnt を従来から TH070 としていたが、直接 TTFont では
flavor・flavorData・sfntVersion を検証していなかった。
実測 (是正前、3グリフ合成フォント全テーブル実体化の構築形・
読込後に宣言だけ書き換えた形): flavor='woff'/'woff2' は
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口を素通りし保存で非対応容器
WOFF/WOFF2 の出力が黙って生成され、flavor='xyz'・1・True は
保存時に未捕捉 AssertionError、flavor=''・False は黙って
通常容器へ正規化された。flavor=None でも flavorData が
残る形はメタデータ等が保存時に黙って落ち、sfntVersion=
'OTTO' は glyf テーブルを持つまま CFF 容器として出力され
再入力で TH070 になる壊れた出力となり、'ttcf'・'XXXX'・
None・属性欠落は保存時に未捕捉例外となった。実 WOFF/
WOFF2 読込・実体化形は従来も loca 生判定の TH070 で
止まっていたが診断が容器を指していなかった。

是正は _check_container_declaration を open_input・
plan_bases・make_plan・apply_modify・generate_payload・
program_from_source の全入口冒頭で呼び、flavor・
flavorData が None でない形と sfntVersion が対応値
(SUPPORTED_SFNT) でない形を既存コード TH070 (新規診断
なし、WOFF/WOFF2・TTC・OTTO は open_input と同じ文面) で
部分変更前に止めることである。輪郭抽出・CapHeight 参照
(extract_outline・cap_height_ref) の WOFF 既存受理は
対象外として維持する。flavor と flavorData の両方を
消した WOFF 由来形や sfntVersion を対応値へ書き換えた形は
通常容器の構築形と区別できず残FAILとする。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜90
と一致)。システムの glyf フォント1,844件は全件
flavor・flavorData とも None・sfntVersion 対応値で
本判定を通り誤拒否0件 (報告参照)。失敗は FAIL 明示・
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


def make_flavor_font(td, flavor):
    """実 WOFF/WOFF2 ファイルを読んで全テーブル実体化した形。"""
    font = make_font(td, lambda f: setattr(f, 'flavor', flavor),
                     constructed=False)
    path = str(Path(td) / f'in.{flavor}')
    font.save(path)
    loaded = TTFont(path, recalcBBoxes=False)
    _order = loaded.getGlyphOrder()
    for tag in list(loaded.keys()):
        _table = loaded[tag]
    return loaded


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

    def set_attr(name, value):
        return lambda f: setattr(f, name, value)

    def del_attr(name):
        return lambda f: delattr(f, name)

    # --- 容器宣言不整合は直接全入口で TH070 ---
    bad_forms = (
        ("flavor='woff'", set_attr('flavor', 'woff'),
         'WOFF/WOFF2 は非対応'),
        ("flavor='woff2'", set_attr('flavor', 'woff2'),
         'WOFF/WOFF2 は非対応'),
        ("flavor='xyz'", set_attr('flavor', 'xyz'), "flavor='xyz'"),
        ("flavor=''", set_attr('flavor', ''), "flavor=''"),
        ('flavor=1', set_attr('flavor', 1), 'flavor=1'),
        ('flavor=True', set_attr('flavor', True), 'flavor=True'),
        ('flavorData 残存', set_attr('flavorData', object()),
         'flavorData'),
        ("sfntVersion='OTTO'", set_attr('sfntVersion', 'OTTO'),
         'CFF 輪郭 (OTTO) は非対応'),
        ("sfntVersion='ttcf'", set_attr('sfntVersion', 'ttcf'),
         'TTC (フォントコレクション) は非対応'),
        ("sfntVersion='XXXX'", set_attr('sfntVersion', 'XXXX'),
         "sfntVersion='XXXX'"),
        ('sfntVersion=None', set_attr('sfntVersion', None),
         'sfntVersion=None'),
        ('sfntVersion=1', set_attr('sfntVersion', 1),
         'sfntVersion=1'),
        ('flavor 欠落', del_attr('flavor'), 'flavor がなく'),
        ('flavorData 欠落', del_attr('flavorData'),
         'flavorData がなく'),
        ('sfntVersion 欠落', del_attr('sfntVersion'),
         'sfntVersion がなく'),
    )
    for label, mutate, needle in bad_forms:
        for entry_label, entry in direct_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'容器宣言 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # apply_modify は部分変更前に止まり集合・順・宣言を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[0][1])
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('容器宣言 flavor=woff -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'WOFF/WOFF2 は非対応')
        check('apply_modify 拒否でテーブル集合・グリフ順・flavor 不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.flavor == 'woff')
    # reader が残る書き換え形も同一境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, bad_forms[0][1], constructed=False)
        expect_th070('容器宣言 flavor=woff reader残存 '
                     '-> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'WOFF/WOFF2 は非対応')
    # 実 WOFF/WOFF2 読込・実体化形も容器の診断で止まる
    # (従来は loca 生判定の TH070 で文面が容器を指さなかった)。
    for entry_label, entry in direct_entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_flavor_font(td, 'woff')
            expect_th070(
                f'WOFF 読込・実体化形 -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'WOFF/WOFF2 は非対応')
    with tempfile.TemporaryDirectory() as td:
        font = make_flavor_font(td, 'woff2')
        expect_th070('WOFF2 読込・実体化形 -> make_plan TH070',
                     lambda: mp.make_plan(font, mp.ModifyConfig(),
                                          mp.Payload()),
                     'WOFF/WOFF2 は非対応')
    # ソース・生成経路も同一境界。
    for entry_label, entry in (
            ('generate_payload',
             lambda font: gen.generate_payload(
                 font, mp.ModifyConfig(), gen.Program())),
            ('program_from_source',
             lambda font: srcmod.program_from_source(
                 font, GLYPH_SRC))):
        for label, mutate, needle in (bad_forms[0], bad_forms[2],
                                      bad_forms[6], bad_forms[7]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'容器宣言 {label} 構築形 '
                    f'-> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)

    # --- 正常形・既存受理は維持 (直接全入口) ---
    normal_forms = (
        ('通常容器', lambda f: None),
        ("sfntVersion='true'", set_attr('sfntVersion', 'true')),
        ("sfntVersion='typ1'", set_attr('sfntVersion', 'typ1')),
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
                check(f'正常容器 {label} 構築形 '
                      f'-> {entry_label} 受理', accepted)
    check('stub 通常容器 -> 本判定受理',
          mp._check_container_declaration(
              SimpleNamespace(flavor=None, flavorData=None,
                              sfntVersion='\x00\x01\x00\x00'))
          is None)
    # 輪郭抽出・CapHeight 参照の WOFF 既存受理は維持する。
    with tempfile.TemporaryDirectory() as td:
        font = make_flavor_font(td, 'woff')
        check('WOFF 読込・実体化形 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT)
        check('WOFF 読込・実体化形 -> cap_height_ref 受理 '
              '(既存境界)',
              gen.cap_height_ref(font) == 1400)

    # --- ファイル入口の WOFF は従来どおり TH070・出力なし ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: setattr(f, 'flavor', 'woff'),
                         constructed=False)
        path = str(Path(td) / 'in.woff')
        font.save(path)
        out = str(Path(td) / 'out.ttf')
        expect_th070('WOFF ファイル -> modify_file TH070',
                     lambda: mp.modify_file(
                         path, out, mp.ModifyConfig(), mp.Payload()),
                     'WOFF/WOFF2 は非対応')
        check('WOFF ファイル modify_file 出力なし',
              not Path(out).exists())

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
        mp._check_container_declaration(font)
        check(f'{label} 容器宣言本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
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
