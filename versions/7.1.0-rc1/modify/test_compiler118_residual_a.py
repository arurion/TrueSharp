#!/usr/bin/env python3
"""compiler118 系統A: 影なし生バイト列形 cmap のソース経路。

compiler117 残FAIL「影のない DefaultTable 生バイト列形
cmap の program_from_source 未捕捉 AttributeError」を
是正した。

実測 (是正前、3グリフ合成フォントの展開済み構築形):
影のない DefaultTable 生バイト列形 cmap (bytes・
bytearray・上書きのないサブクラス・reader 残存形とも)
は plan_bases・make_plan・apply_modify・
generate_payload を受理し保存内容も生バイト列のまま
定まるのに、program_from_source だけが
font.getBestCmap() で未捕捉 AttributeError となった
(post 名と異なる A.alt が U+0041 に対応する形・Mac
のみ・空サブテーブル列の生形でも同じ)。対象限定入口
(_name_to_cp・cap_height_ref・resolve_glyph) は
compiler107 の _best_unicode_cmap で生バイト列の複製を
展開して読めており、入口間で結果が食い違っていた。

是正は、program_from_source の既知グリフ・文字別名の
決定を font.getBestCmap() から _name_to_cp と同じ
_best_unicode_cmap へ寄せることである。優先順は
getBestCmap と同一 (3,10)>(0,6)>(0,4)>(3,1)>(0,3)>
(0,2)>(0,1)>(0,0) で、実体化済み形の結果は不変。
生バイト列は複製を展開して読むだけで元の実体は置き
換えず、保存内容は生バイト列のままである。Unicode
cmap が無い形 (Mac のみ・空サブテーブル列) は従来の
空辞書境界を維持する。影・duck 形の TH070
(compiler117)、破損・空の生バイト列と tables 属性を
併せ持つ生形の既存 TH070 は変えない。新規診断コード
はない。正常入力の生成バイトは不変 (合成入力
673015a6643118e7…、DejaVuSans Modify Align
a44655de8212… は compiler83〜117 と一致)。
システムフォントの誤拒否0確認は報告参照。失敗は
FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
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
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
NOTO_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='expanded',
              glyphs=None):
    base = str(Path(td) / 'base.ttf')
    fullfont.make(base, glyphs or [('H', 0x48, RECT_H),
                                   ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mutate(font)
        return font
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    for subtable in font['cmap'].tables:
        subtable.ensureDecompiled()
    for name in font.getGlyphOrder():
        _glyph = font['glyf'][name]
    if form != 'reader':
        font.reader = None
    mutate(font)
    return font


def raw_cmap(font, cls=DefaultTable, data_type=bytes):
    data = font['cmap'].compile(font)
    table = cls('cmap')
    table.data = data_type(data)
    font.tables['cmap'] = table
    return data


def program(font, source=GLYPH_SRC):
    return srcmod.program_from_source(font, source)


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td),
                            mp.ModifyConfig(), mp.Payload())
    entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
        ('generate_payload',
         lambda font: gen.generate_payload(
             font, mp.ModifyConfig(), gen.Program())),
        ('program_from_source', program),
    )

    # --- 影なし生バイト列形は全入口で受理する ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, raw_cmap)
            try:
                entry(font)
                ok = type(font.tables['cmap']) is DefaultTable
            except Exception:
                ok = False
            check(f'生形cmap -> {entry_label} 受理・実体不変', ok)

    # --- 文字別名は生バイト列の対応で決まる ---
    alias_glyphs = [('H', 0x48, RECT_H), ('A.alt', 0x41, RECT_A)]
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, raw_cmap, glyphs=alias_glyphs)
        table = font.tables['cmap']
        data = bytes(table.data)
        prog = program(font)
        generated = gen.generate_payload(
            font, mp.ModifyConfig(), prog)
        check('生形cmap 別名 -> unicode_cp=0x41',
              prog.glyphs[0].unicode_cp == 0x41)
        check('生形cmap 別名 -> A.alt (gid2) へ解決',
              generated.glyph_gids == {0x41: 2})
        check('生形cmap -> 判定で実体・data 不変',
              font.tables['cmap'] is table
              and bytes(table.data) == data)
        mp.apply_modify(font, mp.ModifyConfig(),
                        generated.payload, generated.plan)
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        instr = {
            name: bool(getattr(reloaded['glyf'][name],
                               'program', None)
                       and reloaded['glyf'][name]
                       .program.getBytecode())
            for name in reloaded.getGlyphOrder()}
        check('生形cmap 保存・再読込で対応保持',
              reloaded.getBestCmap() == {0x41: 'A.alt',
                                         0x48: 'H'})
        check('生形cmap 保存で cmap バイト列保持',
              reloaded['cmap'].compile(reloaded) == data)
        check('生形cmap 命令は A.alt のみ',
              instr == {'.notdef': False, 'H': False,
                        'A.alt': True})
    with tempfile.TemporaryDirectory() as td:
        raw_prog = program(make_font(td, raw_cmap,
                                     glyphs=alias_glyphs))
    with tempfile.TemporaryDirectory() as td:
        mat_prog = program(make_font(td, glyphs=alias_glyphs))
    check('生形と実体化形で Program 一致', raw_prog == mat_prog)

    # 優先順は getBestCmap と同一 ((3,10) が (3,1) に優先)。
    def preference(font):
        for subtable in font['cmap'].tables:
            if (subtable.platformID,
                    subtable.platEncID) == (3, 1):
                subtable.cmap = {0x41: 'H', 0x48: 'H'}
            else:
                subtable.cmap = {0x41: 'A.alt', 0x48: 'H'}
        raw_cmap(font)

    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, preference, glyphs=alias_glyphs)
        generated = gen.generate_payload(
            font, mp.ModifyConfig(), program(font))
        check('生形cmap 優先順 (3,10)>(3,1) で A.alt',
              generated.glyph_gids == {0x41: 2})

    # 補助平面の文字別名も生バイト列から解決する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, raw_cmap,
            glyphs=[('H', 0x48, RECT_H),
                    ('emoji', 0x1F600, RECT_A)])
        prog = program(font, 'glyph("\U0001F600") '
                             f'{{ {MALIGN} }}')
        generated = gen.generate_payload(
            font, mp.ModifyConfig(), prog)
        check('生形cmap 補助平面別名 -> emoji (gid2)',
              prog.glyphs[0].unicode_cp == 0x1F600
              and generated.glyph_gids == {0x1F600: 2})

    # --- 生形の変種もソース経路で受理する ---
    class RawSub(DefaultTable):
        pass

    def mac_only_raw(font):
        font['cmap'].tables = font['cmap'].tables[:1]
        for subtable in font['cmap'].tables:
            subtable.platformID, subtable.platEncID = 1, 0
        raw_cmap(font)

    def empty_subtables_raw(font):
        table = DefaultTable('cmap')
        table.data = b'\x00\x00\x00\x00'
        font.tables['cmap'] = table

    def table_version_raw(font):
        raw_cmap(font)
        font.tables['cmap'].tableVersion = 9

    for label, mutate in (
            ('bytearray data',
             lambda f: raw_cmap(f, data_type=bytearray)),
            ('上書きなしサブクラス',
             lambda f: raw_cmap(f, cls=RawSub)),
            ('tableVersion属性', table_version_raw),
            ('Macのみ (Unicode cmapなし)', mac_only_raw),
            ('空サブテーブル列', empty_subtables_raw)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                program(font)
                ok = True
            except Exception:
                ok = False
            check(f'生形cmap {label} -> program 受理', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, raw_cmap, form='reader')
        table = font.tables['cmap']
        try:
            program(font)
            ok = font.tables['cmap'] is table
        except Exception:
            ok = False
        check('生形cmap reader残存 -> program 受理・復活なし', ok)

    # --- 既存 TH070 境界は変えない ---
    def raw_shadow(font):
        raw_cmap(font)
        font.tables['cmap'].getBestCmap = \
            lambda *a, **k: {0x41: 'H'}

    class DuckRaw(DefaultTable):
        def getBestCmap(self, *args, **kwargs):
            return {0x41: 'H'}

    for label, mutate in (
            ('生形getBestCmap影', raw_shadow),
            ('生形duckクラス',
             lambda f: raw_cmap(f, cls=DuckRaw))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(
                f'{label} -> program TH070 (compiler117維持)',
                lambda font=font: program(font),
                'テーブル cmap の getBestCmap が上書きされており')

    def corrupt_raw(font):
        table = DefaultTable('cmap')
        table.data = b'\x00\x00\x00\x01\xff\xff'
        font.tables['cmap'] = table

    def empty_raw(font):
        table = DefaultTable('cmap')
        table.data = b''
        font.tables['cmap'] = table

    def raw_plus_tables(font):
        raw_cmap(font)
        font.tables['cmap'].tables = []

    for label, mutate in (('破損生バイト列', corrupt_raw),
                          ('空生バイト列', empty_raw),
                          ('tables属性併存', raw_plus_tables)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            expect_th070(f'{label} -> program TH070 (既存文面)',
                         lambda font=font: program(font),
                         'cmap')

    # --- 実体化形・lazy 形の既存受理は維持する ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td)
        try:
            program(font)
            ok = True
        except Exception:
            ok = False
        check('実体化形cmap -> program 受理 (維持)', ok)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, form='lazy')
        try:
            program(font)
            ok = True
        except Exception:
            ok = False
        check('lazy 未実体化 -> program 受理 (維持)', ok)

    # --- 実フォントを生形化してもソース経路で受理する ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO)):
        if not Path(path).is_file():
            check(f'{label} 生形program (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            if tag != 'GlyphOrder':
                _table = font[tag]
        raw_cmap(font)
        font.reader = None
        prog = program(font, f'glyph("H") {{ {MALIGN} }}')
        check(f'{label} 生形cmap -> program 受理・実体不変',
              prog.glyphs[0].unicode_cp == 0x48
              and type(font.tables['cmap']) is DefaultTable)
    if Path(NOTO_EMOJI).is_file():
        expect_th070('NotoColorEmoji (glyf無し) -> open_input TH070',
                     lambda: mp.open_input(NOTO_EMOJI),
                     '必須テーブル glyf がない')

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
