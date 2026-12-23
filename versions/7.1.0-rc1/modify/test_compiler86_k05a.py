#!/usr/bin/env python3
"""compiler86 系統A: Unicode cmap を持たない形の
ソース・生成経路の是正。

compiler85 で残FAILとして残した部分を閉じる。Unicode
cmap を持たない形 (空 cmap・Mac/symbol 等の非Unicode
サブテーブルのみ・形式14のみ) では getBestCmap() が
None を返し、program_from_source・modify_source が
modify/source.py の cmap 反復で未捕捉 TypeError、
generate_payload の gid/name 幾何ops が
modify/generate.py の cap_height_ref で未捕捉
AttributeError となっていた。

是正は一律停止 (TH070) ではなく、各箇所で None を
空辞書として扱うことである (source.py の _name_to_cp
と program_from_source、generate.py の
cap_height_ref)。根拠は空の Unicode 辞書形の既存
挙動との一致であり、本テストで対照として固定する:
- program_from_source は受理する (宣言グリフは
  unicode_cp へ写る)。
- modify_source は宣言グリフについて既存コード
  TH071 (compiler85 の resolve_glyph 判定。新規診断
  なし) で止まり、出力は作らない。宣言の無いソース
  (空ソース、[[modify.glyphs]] の gid/name 指定のみ)
  は受理し、cmap バイトを保持する。
- generate_payload の gid/name 幾何ops は受理する。
  CapHeight 参照は H 不在時の head.yMax フォール
  バック (仕様5.7.4.2) へ落ちる。unicode_cp 指定は
  TH071 のままである。
保持経路と gid/name 指定は正当な既存受理であり、
誤拒否を追加しない。正常入力バイトは不変
(合成入力の modify_source 出力 673015a6643118e7…、
DejaVuSans Modify Align 出力 a44655de8212… は
compiler83/84/85 と一致)。複数文字の post 名宣言は
空 Unicode 辞書形と同様に TH071 (診断あり。未捕捉
例外ではない) で、name 指定の生成は受理する。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言では
ない。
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
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]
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


def build_base(path, alpha=False):
    name = 'Alpha' if alpha else 'A'
    fullfont.make(path, [('H', 0x48, RECT), (name, 0x41, RECT)],
                  [1000, 1000], lsbs=[100, 100])


def subtable(fmt, platform, enc, cmap):
    sub = CmapSubtable.newSubtable(fmt)
    sub.platformID, sub.platEncID, sub.language = platform, enc, 0
    sub.cmap = dict(cmap)
    return sub


# Unicode cmap を持たない形 (ファイルとして保存できる形)。
VARIANTS = {
    '空cmap': lambda tabs: [],
    'Mac(1,0)形式6のみ': lambda tabs: [
        subtable(6, 1, 0, {0x41: 'A', 0x48: 'H'})],
    'symbol(3,0)形式4のみ': lambda tabs: [
        subtable(4, 3, 0, {0xF041: 'A', 0xF048: 'H'})],
    'Windows非Unicode(3,2)形式4のみ': lambda tabs: [
        subtable(4, 3, 2, {0x41: 'A', 0x48: 'H'})],
}


def variant_file(td, make_tables, alpha=False):
    base = str(Path(td) / 'base.ttf')
    build_base(base, alpha=alpha)
    font = TTFont(base, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    font['cmap'].tables = make_tables(font['cmap'].tables)
    path = str(Path(td) / 'in.ttf')
    font.save(path)
    return path


def direct_font(path):
    font = TTFont(path, recalcBBoxes=False)
    _order = font.getGlyphOrder()
    for tag in list(font.keys()):
        _table = font[tag]
    return font


def expect_th071(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH071
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def geo_payload(font, **kw):
    return gen.generate_payload(
        font, mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(ops=list(OPS), **kw)]))


def main() -> int:
    # --- Unicode cmap を持たない各形: ソース・生成経路は
    #     空辞書形と同一に振る舞い、未捕捉例外を出さない ---
    for label, make_tables in VARIANTS.items():
        with tempfile.TemporaryDirectory() as td:
            path = variant_file(td, make_tables)
            probe = TTFont(path, recalcBBoxes=False)
            check(f'{label}: getBestCmap は None',
                  probe.getBestCmap() is None)
            prog = srcmod.program_from_source(
                direct_font(path), GLYPH_SRC)
            check(f'{label}: program_from_source 受理 '
                  '(unicode_cp=U+0041・ops2件)',
                  len(prog.glyphs) == 1
                  and prog.glyphs[0].unicode_cp == 0x41
                  and len(prog.glyphs[0].ops) == 2)
            check(f'{label}: program_from_source 空ソース受理',
                  srcmod.program_from_source(
                      direct_font(path), '').glyphs == [])
            out = str(Path(td) / 'o.ttf')
            expect_th071(
                f'{label}: modify_source 宣言あり -> TH071',
                lambda path=path, out=out: srcmod.modify_source(
                    path, out, mp.ModifyConfig(), GLYPH_SRC),
                'Unicode cmap を持たず', 'U+0041')
            check(f'{label}: modify_source TH071 で出力なし',
                  not Path(out).exists())
            out_empty = str(Path(td) / 'o_empty.ttf')
            srcmod.modify_source(path, out_empty,
                                 mp.ModifyConfig(), '')
            check(f'{label}: modify_source 空ソース受理・'
                  'cmapバイト保持',
                  Path(out_empty).exists()
                  and mp.table_bytes(path, 'cmap')
                  == mp.table_bytes(out_empty, 'cmap'))
            font = direct_font(path)
            font['head'].yMax = 1234
            check(f'{label}: cap_height_ref は head.yMax '
                  'フォールバック',
                  gen.cap_height_ref(font) == 1234)
            by_gid = geo_payload(direct_font(path), gid=2)
            check(f'{label}: generate_payload gid幾何ops 受理',
                  by_gid.target_gids == [2]
                  and bool(by_gid.payload.glyph_instr.get(2)))
            by_name = geo_payload(direct_font(path), name='A')
            check(f'{label}: generate_payload name幾何ops 受理・'
                  'gid指定と同一命令列',
                  by_name.target_gids == [2]
                  and by_name.payload.glyph_instr
                  == by_gid.payload.glyph_instr)
            expect_th071(
                f'{label}: generate_payload unicode_cp幾何ops '
                '-> TH071',
                lambda path=path: geo_payload(
                    direct_font(path), unicode_cp=0x41),
                'Unicode cmap を持たず', 'U+0041')
            check(f'{label}: _name_to_cp 単文字は符号位置',
                  srcmod._name_to_cp(direct_font(path), 'A')
                  == 0x41)
            expect_th071(
                f'{label}: _name_to_cp 対応なし名 -> TH071',
                lambda path=path: srcmod._name_to_cp(
                    direct_font(path), 'longname'),
                '対応する Unicode がない')

    # 形式14 (0,5) のみも getBestCmap は None (直接形。
    # ファイル保存は OS/2 再計算が cmap 辞書を要求する
    # ため直接形で測る)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)

        def f14_font():
            font = direct_font(base)
            sub = CmapSubtable.newSubtable(14)
            sub.platformID, sub.platEncID, sub.language = 0, 5, 0xFF
            sub.cmap = {}
            sub.uvsDict = {0xFE00: [(0x41, 'A')]}
            font['cmap'].tables = [sub]
            return font

        prog = srcmod.program_from_source(f14_font(), GLYPH_SRC)
        check('形式14のみ直接形: getBestCmap は None・'
              'program_from_source 受理',
              f14_font().getBestCmap() is None
              and len(prog.glyphs) == 1
              and prog.glyphs[0].unicode_cp == 0x41)
        font = f14_font()
        font['head'].yMax = 1234
        check('形式14のみ直接形: cap_height_ref は '
              'head.yMax フォールバック',
              gen.cap_height_ref(font) == 1234)
        check('形式14のみ直接形: generate_payload '
              'gid/name幾何ops 受理',
              geo_payload(f14_font(), gid=2).target_gids == [2]
              and geo_payload(f14_font(),
                              name='A').target_gids == [2])
        expect_th071('形式14のみ直接形: generate_payload '
                     'unicode_cp幾何ops -> TH071',
                     lambda: geo_payload(f14_font(),
                                         unicode_cp=0x41),
                     'Unicode cmap を持たず')

    # --- 空の Unicode 辞書形との対照 (None ではない)。
    #     上の各形と同一の受理・診断であることが是正の根拠 ---
    with tempfile.TemporaryDirectory() as td:
        path = variant_file(td, lambda tabs: [subtable(4, 3, 1, {})])
        check('空Unicode辞書: getBestCmap は空辞書',
              TTFont(path).getBestCmap() == {})
        check('空Unicode辞書: program_from_source 受理 (対照)',
              len(srcmod.program_from_source(
                  direct_font(path), GLYPH_SRC).glyphs) == 1)
        out = str(Path(td) / 'o.ttf')
        expect_th071('空Unicode辞書: modify_source -> TH071 '
                     '(対照)',
                     lambda: srcmod.modify_source(
                         path, out, mp.ModifyConfig(), GLYPH_SRC),
                     'U+0041 が cmap にない')
        font = direct_font(path)
        font['head'].yMax = 1234
        check('空Unicode辞書: cap_height_ref は head.yMax '
              '(対照)',
              gen.cap_height_ref(font) == 1234)
        check('空Unicode辞書: generate_payload gid幾何ops '
              '受理 (対照)',
              geo_payload(direct_font(path),
                          gid=2).target_gids == [2])

    # --- [[modify.glyphs]] 設定経由 (空cmap) ---
    with tempfile.TemporaryDirectory() as td:
        path = variant_file(td, VARIANTS['空cmap'])
        out = str(Path(td) / 'o.ttf')
        srcmod.modify_source(
            path, out, mp.ModifyConfig(glyphs=[{'gid': 2}]), '')
        check('空cmap config gid指定+空ソース: '
              'modify_source 受理・cmapバイト保持',
              Path(out).exists()
              and mp.table_bytes(path, 'cmap')
              == mp.table_bytes(out, 'cmap'))
        prog = srcmod.program_from_source(
            direct_font(path), '',
            mp.ModifyConfig(glyphs=[{'name': 'A'}]))
        check('空cmap config name指定+空ソース: '
              'program_from_source 受理 (gid=2)',
              len(prog.glyphs) == 1 and prog.glyphs[0].gid == 2)
        expect_th071(
            '空cmap config unicode指定+空ソース -> TH071',
            lambda: srcmod.program_from_source(
                direct_font(path), '',
                mp.ModifyConfig(glyphs=[{'unicode': 0x41}])),
            'Unicode cmap を持たず')
        expect_th071(
            '空cmap config gid指定+宣言あり -> TH071 '
            '(宣言の unicode 解決)',
            lambda: srcmod.program_from_source(
                direct_font(path), GLYPH_SRC,
                mp.ModifyConfig(glyphs=[{'gid': 2}])),
            'Unicode cmap を持たず', 'U+0041')

    # --- 複数文字の post 名宣言: 空辞書形と同様 TH071
    #     (診断あり)。name 指定の生成自体は受理する ---
    with tempfile.TemporaryDirectory() as td:
        alpha_src = f'glyph("Alpha") {{ {MALIGN} }}'
        path = variant_file(td, VARIANTS['空cmap'], alpha=True)
        expect_th071(
            '空cmap 複数文字post名宣言 -> TH071',
            lambda: srcmod.program_from_source(
                direct_font(path), alpha_src),
            "'Alpha'", '対応する Unicode がない')
        check('空cmap 複数文字post名: generate_payload '
              'name幾何ops 受理',
              geo_payload(direct_font(path),
                          name='Alpha').target_gids == [2])
        base = str(Path(td) / 'base_alpha.ttf')
        build_base(base, alpha=True)
        check('正常 複数文字post名宣言: '
              'program_from_source 受理 (対照)',
              srcmod.program_from_source(
                  direct_font(base), alpha_src)
              .glyphs[0].unicode_cp == 0x41)

    # --- 正常入力は従来どおり・バイト不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        out = str(Path(td) / 'o.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        digest = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('正常: modify_source 出力バイト不変',
              digest.startswith('673015a6643118e7'),
              f'({digest[:16]}…)')
        font = direct_font(base)
        font['head'].yMax = 1234
        check('正常: cap_height_ref は H の ymax '
              '(head.yMax ではない)',
              gen.cap_height_ref(font) == 1400)
        check('正常: generate_payload unicode_cp 幾何ops 受理',
              geo_payload(direct_font(base),
                          unicode_cp=0x41).target_gids == [2])
    if Path(DEJAVU).is_file():
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            digest = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check('Modify Align: 出力バイト不変 '
                  '(compiler83/84/85 と一致)',
                  digest.startswith('a44655de8212'),
                  f'({digest[:12]}…)')

    # --- 実フォント (Unicode cmap あり、誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} Unicode cmap '
                  '(ファイル無しのため対象外)', True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        best = font.getBestCmap()
        gid = mp.resolve_glyph(font, unicode_cp=0x48)
        check(f'{label} Unicode cmap あり・resolve H・'
              'cap_height_ref 受理',
              bool(best) and font.getGlyphOrder()[gid]
              == best[0x48] and gen.cap_height_ref(font) > 0,
              f'(cmap={len(best or {})}, gid={gid})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
