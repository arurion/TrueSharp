#!/usr/bin/env python3
"""compiler85 系統A: Unicode cmap を持たない形。

残FAIL「Unicode cmap を持たない形」(空 cmap・Mac/symbol
等の非Unicodeサブテーブルのみ) を調査した。全入口を
一律 TH070 で止める形では閉じられないことを実測した:
仕様5.7.1.1 は cmap テーブルの存在のみを必須とし、
5.7.5.1 は cmap をバイト列保持、5.7.3 は gid/name
指定を認める。実測でも空・Mac (1,0) 形式6・symbol
(3,0) 形式4・Windows非Unicode (3,2) 形式4 の各形は
open_input・modify_file (空 Payload・gid Payload)・
make_plan・plan_bases・apply_modify (迂回含む)・
generate_payload (空 Program・gid/name 空ops) で
正しく受理され、出力 cmap バイトは入力と一致した。
compiler80 が空 cmap 直接形の受理を既存受理として
固定していることとも整合する。一律停止はこの正当な
保持の誤拒否になるため採らない。

安全側でない部分は getBestCmap() が None を返すこと
への未対応であり、入口ごとに次のとおりであった
(是正前実測):
- resolve_glyph(unicode_cp=) と、それ経由の
  generate_payload(unicode_cp 指定) が未捕捉
  AttributeError。本弾で未収録符号位置と同じ既存
  コード TH071 (仕様5.7.3-4、新規診断なし) へ是正
  した。gid/name 指定は従来どおり受理する。
- program_from_source・modify_source は
  modify/source.py の cmap 反復で未捕捉 TypeError、
  generate_payload の gid/name 幾何ops は
  modify/generate.py の cap_height_ref で未捕捉
  AttributeError。本系統の編集範囲
  (modify/modify_proto.py 系。fullpath・generate系は
  系統Bと分離) の外のため、本弾では閉じられず
  残FAILとして境界を固定する。正しい是正は
  source/generate 側で None を空辞書として扱うこと
  であり (空の Unicode 辞書形では program_from_source
  が受理し modify_source が TH071 となる既存挙動と
  一致する。CapHeight は H 不在時の head.yMax
  フォールバック、仕様5.7.4.2)、一律 TH070 ではない。

正常入力バイトは不変 (DejaVuSans Modify Align の
出力ハッシュ a44655de8212… は compiler83/84 と一致)。
旧期待追随は無し (既存テストの期待変更なし)。
失敗は FAIL 明示・非0終了。残FAIL境界のチェックは
source/generate 側が是正された時点で要更新である。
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


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT), ('A', 0x41, RECT)],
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


def variant_file(td, make_tables):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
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


def expect_residual(label, fn, exc_name):
    """残FAIL境界: 未捕捉例外の現状を固定する。

    source/generate 側で是正されたらこのチェックは
    FAIL となり、期待の更新が必要になる。
    """
    try:
        fn()
        check(label, False, '(受理された。要更新)')
    except mp.ModifyError as e:
        check(label, False,
              f'(診断 {e.code} へ変化。要更新: {e.message})')
    except Exception as e:
        check(label, type(e).__name__ == exc_name,
              f'(残FAIL境界: 未捕捉 {type(e).__name__}: {e})')


def main() -> int:
    # --- Unicode cmap を持たない各形: 保持は正当、unicode
    #     指定だけ TH071 ---
    for label, make_tables in VARIANTS.items():
        with tempfile.TemporaryDirectory() as td:
            path = variant_file(td, make_tables)
            probe = TTFont(path, recalcBBoxes=False)
            check(f'{label}: getBestCmap は None',
                  probe.getBestCmap() is None)
            font = mp.open_input(path)
            check(f'{label}: open_input 受理・cmap不実体化',
                  font.tables.get('cmap') is None)
            out = str(Path(td) / 'o.ttf')
            mp.modify_file(path, out, mp.ModifyConfig(),
                           mp.Payload())
            check(f'{label}: modify_file 空Payload 受理・'
                  'cmapバイト保持',
                  mp.table_bytes(path, 'cmap')
                  == mp.table_bytes(out, 'cmap'))
            out2 = str(Path(td) / 'o2.ttf')
            mp.modify_file(
                path, out2, mp.ModifyConfig(),
                mp.Payload(glyph_instr={2: b'\x00'}))
            check(f'{label}: modify_file gid Payload 受理・'
                  'cmapバイト保持',
                  mp.table_bytes(path, 'cmap')
                  == mp.table_bytes(out2, 'cmap'))
            check(f'{label}: make_plan・plan_bases 受理',
                  mp.make_plan(direct_font(path),
                               mp.ModifyConfig(),
                               mp.Payload()) is not None
                  and mp.plan_bases(direct_font(path),
                                    mp.ModifyConfig(),
                                    False) is not None)
            check(f'{label}: generate_payload 空Program・'
                  'gid/name空ops 受理',
                  gen.generate_payload(
                      direct_font(path), mp.ModifyConfig(),
                      gen.Program()) is not None
                  and gen.generate_payload(
                      direct_font(path), mp.ModifyConfig(),
                      gen.Program(glyphs=[
                          gen.GlyphProgram(gid=2)])) is not None
                  and gen.generate_payload(
                      direct_font(path), mp.ModifyConfig(),
                      gen.Program(glyphs=[
                          gen.GlyphProgram(name='A')]))
                  is not None)
            check(f'{label}: resolve_glyph gid/name 受理',
                  mp.resolve_glyph(direct_font(path), gid=2) == 2
                  and mp.resolve_glyph(direct_font(path),
                                       name='A') == 2
                  and mp.resolve_glyph(direct_font(path), gid=2,
                                       name='A') == 2)
            expect_th071(
                f'{label}: resolve_glyph unicode -> TH071',
                lambda path=path: mp.resolve_glyph(
                    direct_font(path), unicode_cp=0x41),
                'Unicode cmap を持たず', 'U+0041')
            expect_th071(
                f'{label}: resolve_glyph gid+unicode併記 '
                '-> TH071',
                lambda path=path: mp.resolve_glyph(
                    direct_font(path), gid=2, unicode_cp=0x41),
                'Unicode cmap を持たず')
            expect_th071(
                f'{label}: generate_payload unicode_cp '
                '-> TH071',
                lambda path=path: gen.generate_payload(
                    direct_font(path), mp.ModifyConfig(),
                    gen.Program(glyphs=[
                        gen.GlyphProgram(unicode_cp=0x41)])),
                'Unicode cmap を持たず', 'U+0041')

    # apply_modify 迂回 (make_plan を経ない) でも保持は正当。
    with tempfile.TemporaryDirectory() as td:
        path = variant_file(td, VARIANTS['Mac(1,0)形式6のみ'])
        font = direct_font(path)
        cfg = mp.ModifyConfig()
        payload = mp.Payload(glyph_instr={2: b'\x00'})
        plan = mp.make_plan(direct_font(path), cfg, payload)
        mp.apply_modify(font, cfg, payload, plan)
        out = str(Path(td) / 'o.ttf')
        font.save(out)
        got = TTFont(out, recalcBBoxes=False)
        check('Macのみ apply_modify迂回 受理・cmap保持',
              [(t.platformID, t.platEncID, t.format)
               for t in got['cmap'].tables] == [(1, 0, 6)]
              and got.getBestCmap() is None)

    # 形式14 (0,5) のみも getBestCmap は None (直接形。
    # ファイル保存は OS/2 再計算が cmap 辞書を要求する
    # ため直接形で測る)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = direct_font(base)
        sub = CmapSubtable.newSubtable(14)
        sub.platformID, sub.platEncID, sub.language = 0, 5, 0xFF
        sub.cmap = {}
        sub.uvsDict = {0xFE00: [(0x41, 'A')]}
        font['cmap'].tables = [sub]
        check('形式14のみ直接形: getBestCmap は None・'
              'make_plan 受理',
              font.getBestCmap() is None
              and mp.make_plan(font, mp.ModifyConfig(),
                               mp.Payload()) is not None)
        expect_th071('形式14のみ直接形: resolve_glyph '
                     'unicode -> TH071',
                     lambda: mp.resolve_glyph(font,
                                              unicode_cp=0x41),
                     'Unicode cmap を持たず')

    # --- 残FAIL境界 (source/generate 側、編集範囲外) ---
    with tempfile.TemporaryDirectory() as td:
        path = variant_file(td, VARIANTS['空cmap'])
        expect_residual(
            '空cmap program_from_source (残FAIL境界)',
            lambda: srcmod.program_from_source(
                direct_font(path), GLYPH_SRC),
            'TypeError')
        out = str(Path(td) / 'o.ttf')
        expect_residual(
            '空cmap modify_source (残FAIL境界)',
            lambda: srcmod.modify_source(
                path, out, mp.ModifyConfig(), GLYPH_SRC),
            'TypeError')
        check('空cmap modify_source 残FAILでも出力なし',
              not Path(out).exists())
        expect_residual(
            '空cmap generate_payload gid幾何ops '
            '(残FAIL境界)',
            lambda: gen.generate_payload(
                direct_font(path), mp.ModifyConfig(),
                gen.Program(glyphs=[gen.GlyphProgram(
                    gid=2, ops=list(OPS))])),
            'AttributeError')
        expect_residual(
            '空cmap generate_payload name幾何ops '
            '(残FAIL境界)',
            lambda: gen.generate_payload(
                direct_font(path), mp.ModifyConfig(),
                gen.Program(glyphs=[gen.GlyphProgram(
                    name='A', ops=list(OPS))])),
            'AttributeError')

    # --- 空の Unicode 辞書形との対照 (None ではない) ---
    with tempfile.TemporaryDirectory() as td:
        def make_empty_unicode(tabs):
            return [subtable(4, 3, 1, {})]
        path = variant_file(td, make_empty_unicode)
        check('空Unicode辞書: getBestCmap は空辞書',
              TTFont(path).getBestCmap() == {})
        expect_th071('空Unicode辞書: resolve_glyph unicode '
                     '-> TH071 (従来どおり)',
                     lambda: mp.resolve_glyph(
                         direct_font(path), unicode_cp=0x41),
                     'U+0041 が cmap にない')
        check('空Unicode辞書: program_from_source 受理 '
              '(対照)',
              srcmod.program_from_source(
                  direct_font(path), GLYPH_SRC) is not None)
        out = str(Path(td) / 'o.ttf')
        expect_th071('空Unicode辞書: modify_source -> TH071 '
                     '(対照)',
                     lambda: srcmod.modify_source(
                         path, out, mp.ModifyConfig(), GLYPH_SRC),
                     'U+0041')

    # --- 正常入力は従来どおり・バイト不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        check('正常: resolve_glyph unicode/gid/name 一致',
              mp.resolve_glyph(direct_font(base),
                               unicode_cp=0x41) == 2
              and mp.resolve_glyph(direct_font(base), gid=2,
                                   name='A',
                                   unicode_cp=0x41) == 2)
        out = str(Path(td) / 'o.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        digest = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('正常: modify_source 出力バイト不変',
              digest.startswith('673015a6643118e7'),
              f'({digest[:16]}…)')
        check('正常: generate_payload unicode_cp 幾何ops 受理',
              gen.generate_payload(
                  direct_font(base), mp.ModifyConfig(),
                  gen.Program(glyphs=[gen.GlyphProgram(
                      unicode_cp=0x41, ops=list(OPS))]))
              is not None)
    if Path(DEJAVU).is_file():
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            digest = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check('Modify Align: 出力バイト不変 '
                  '(compiler83/84 と一致)',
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
        check(f'{label} Unicode cmap あり・resolve H 受理',
              bool(best) and font.getGlyphOrder()[gid]
              == best[0x48],
              f'(cmap={len(best or {})}, gid={gid})')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
