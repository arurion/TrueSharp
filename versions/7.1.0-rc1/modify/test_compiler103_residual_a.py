#!/usr/bin/env python3
"""compiler103 系統A: 任意テーブル実体 None の全入口統一。

残FAIL「任意テーブルの実体 None の残り」を是正した。実測
(是正前、3グリフ合成フォントの構築形と DejaVuSans の
reader 残存形・lazy 形): GSUB・GPOS・GDEF・FFTM 等の
実体 None (font.tables[tag] = None) は plan_bases・
make_plan・apply_modify・generate_payload・
program_from_source の全入口を受理し、保存時に未捕捉
AttributeError となった。prep・fpgm・cvt の None は
構築形で plan_bases・make_plan・apply_modify・
generate_payload が未捕捉 KeyError、reader 残存形・
lazy 形では入口内で生バイト列から黙って復活して受理
された。DSIG の None は make_plan・apply_modify・
generate_payload が未捕捉 KeyError、plan_bases・
program_from_source は受理した。未知版 OS/2 の生バイト
保持は意味が定まる保持形のため既存受理を維持し、今回の
対象にしていない。cap_height_ref の cmap・glyf 欠落時
KeyError も対象限定入口の残FAILとして維持する。

是正は _check_table_entities を新設し (既存コード TH070、
新規診断なし)、open_input・plan_bases・make_plan・
apply_modify・generate_payload・program_from_source の
全入口で、実体化・DSIG 判定で None が置き換わる・未捕捉
例外になる前に判定することである。必須テーブル
(compiler102) と kern・gasp・name・OS/2・hhea/vhea
(compiler96〜100) は既存文面を維持するため本判定では
除く。lazy 未実体化・stub 辞書形・extract_outline・
cap_height_ref の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜
102 と一致)。システムフォントの誤拒否0確認は報告参照。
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
# 任意テーブルの代表: 保持系・命令系・署名・未知タグ・
# メトリクス対の片側 (vmtx) を含む。
ARBITRARY_TAGS = ('DSIG', 'GDEF', 'GSUB', 'GPOS', 'prep',
                  'fpgm', 'cvt ', 'FFTM', 'BASE', 'hdmx',
                  'vmtx', 'XYZW')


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
        ('program_from_source',
         lambda font: srcmod.program_from_source(
             font, GLYPH_SRC)),
    )

    def entity_none(*tags):
        def mutate(font):
            for tag in tags:
                font.tables[tag] = None
        return mutate

    # 任意テーブル実体 None: 代表12タグ全て全入口で TH070。
    # (是正前は GSUB 等が全入口受理・保存時未捕捉例外、
    # prep/fpgm/cvt/DSIG は一部入口で未捕捉 KeyError)
    for tag in ARBITRARY_TAGS:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, entity_none(tag))
                expect_th070(
                    f'{tag}実体None 構築形 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体が None')
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('GSUB'))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('GSUB実体None -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'テーブル GSUB の実体が None')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['GSUB'] is None)
    # reader が残る形・lazy 形も同一境界 (実 DejaVuSans)。
    # (是正前は prep が生バイト列から黙って復活し、GSUB は
    # None のまま受理された)
    if Path(DEJAVU).is_file():
        for tag in ('GSUB', 'prep'):
            for entry_label, entry in (entries[0], entries[1],
                                       entries[4]):
                font = TTFont(DEJAVU, recalcBBoxes=False)
                for known in list(font.keys()):
                    _table = font[known]
                font.tables[tag] = None
                expect_th070(
                    f'{tag}実体None reader残存 -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体が None')
                check(f'{tag}実体None reader残存 -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables[tag] is None)
            for entry_label, entry in (entries[0], entries[1]):
                font = TTFont(DEJAVU, lazy=True,
                              recalcBBoxes=False)
                font.tables[tag] = None
                expect_th070(
                    f'{tag}実体None lazy -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の実体が None')
    # 複合形の優先順: 必須実体 None が任意より先、任意同士は
    # tables 挿入順の先頭を指す (全入口で同じ)。
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none('GSUB', 'hmtx'))
            expect_th070(
                f'GSUB+hmtx実体None -> {entry_label} は必須文面',
                lambda font=font, entry=entry: entry(font),
                '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('GPOS', 'GSUB'))
        expect_th070('GPOS+GSUB実体None -> plan_bases は挿入順先頭',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     'テーブル GPOS の実体が None')
    # 既存個別判定の文面は維持する (本判定では除く)。
    for tag in ('kern', 'gasp', 'name', 'OS/2'):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, entity_none(tag))
            expect_th070(
                f'{tag}実体None -> plan_bases は既存文面 (維持)',
                lambda font=font: mp.plan_bases(
                    font, mp.ModifyConfig(), False),
                f'{tag} テーブルが構造として読めない',
                'テーブル実体が None である')

    # --- 正常形・既存受理は維持 (直接全入口) ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, lambda f: None)
            try:
                entry(font)    # apply_modify は None を返す
                accepted = True
            except Exception:
                accepted = False
            check(f'正常形 構築形 -> {entry_label} 受理',
                  accepted)
    # lazy 未実体化は本判定で実体化しない。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check('lazy 未実体化 -> 本判定受理・任意テーブル未実体化',
              all(tag not in font.tables
                  for tag in ARBITRARY_TAGS))
        check('lazy 正常形 -> plan_bases 受理・cmap/hmtx未実体化',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None
              and 'cmap' not in font.tables
              and 'hmtx' not in font.tables)
    # stub 形: 辞書形は値 None が存在を表す既存境界を維持し、
    # tables 形の任意実体 None は TH070 である。
    check('stub 辞書形 GSUB値None -> 本判定受理 (維持)',
          mp._check_table_entities({'GSUB': None}) is None)
    expect_th070('stub tables形 GSUB実体None -> 本判定 TH070',
                 lambda: mp._check_table_entities(SimpleNamespace(
                     tables={'GSUB': None})),
                 'テーブル GSUB の実体が None')
    check('stub tables形 全実体あり -> 本判定受理',
          mp._check_table_entities(SimpleNamespace(
              tables={'GSUB': object()})) is None)
    check('stub tablesなし -> 本判定受理 (既存判定へ委譲)',
          mp._check_table_entities(SimpleNamespace()) is None)
    # 輪郭抽出・CapHeight 参照の対象限定受理は維持する
    # (任意実体 None は対象外。cmap/glyf 欠落時の
    # cap_height_ref KeyError は残FAILとして報告に明記)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('GSUB'))
        check('GSUB実体None -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('GSUB実体None -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: f.__delitem__('cmap'))
        check('cmap欠落 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
    # ファイル入口の正常形は受理する。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        check('正常形 -> open_input 受理',
              mp.open_input(base) is not None)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check(f'{label} 任意本判定・plan_bases 受理',
              'cmap' not in font.tables
              and 'hmtx' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    # glyf/loca を持たないカラー絵文字は従来から非対応であり、
    # open_input でも glyf 欠落 TH070 である (誤拒否ではない)。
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
