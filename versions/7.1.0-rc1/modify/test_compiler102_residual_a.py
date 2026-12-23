#!/usr/bin/env python3
"""compiler102 系統A: 必須テーブル欠落・実体 None の全入口統一。

残FAIL「必須テーブル内容の構造不正全般の残り」から、必須
テーブル (head・maxp・hhea・hmtx・cmap・glyf・loca・post)
の欠落・実体 None の入口不整合を是正した。実測 (是正前、
3グリフ合成フォントの構築形・reader 残存形・lazy 形):
cmap 欠落は plan_bases を受理し保存すると cmap を欠いた
出力が黙って生成され、cmap・glyf 欠落は
program_from_source が未捕捉 KeyError となった
(open_input・make_plan・apply_modify・generate_payload は
TH070)。必須テーブルの実体が明示的に None の形
(font.tables[tag] = None) は、hmtx では全入口
(plan_bases・make_plan・apply_modify・generate_payload・
program_from_source) を受理し保存時に未捕捉
AttributeError となり、glyf では generate_payload・
program_from_source が未捕捉 KeyError、reader が残る
cmap・hmtx の None は全入口を受理し保存時に未捕捉
AttributeError となった。未知版 OS/2 の生バイト保持は
意味が定まる保持形のため既存受理を維持し、今回の対象に
していない。

是正は _check_required_tables に実体 None 判定を加え
(compiler66 の欠落判定と同一関数・既存コード TH070、
新規診断なし)、plan_bases・generate_payload・
program_from_source では実体 None だけを入口直後に
(実体化で None が置き換わる前に捕捉)、欠落を含む全判定を
メトリクステーブル対判定 (compiler101) の直後に行う
ことである。open_input・make_plan・apply_modify は従来
位置の全判定で同じ境界になる (modify_file は open_input
経由)。既存構造診断・対判定が先に立つ優先順は変えず、
hhea/hmtx 欠落の対文面も従来どおりである。実体 None の
文面は「必須テーブル {tag} の実体が None で構造として
読めない」に統一した (従来 TH070 だった形もコードは
不変)。lazy 未実体化・stub 辞書形・vhea/vmtx 両方なし・
extract_outline の対象限定受理は維持する。正常入力の
生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜
101 と一致)。システムフォントの誤拒否0確認は報告参照。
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
from fontTools.ttLib import TTFont, newTable  # noqa: E402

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


def add_vhea(font):
    vhea = newTable('vhea')
    vhea.tableVersion = 0x00011000
    vhea.ascent, vhea.descent, vhea.lineGap = 1400, 0, 0
    vhea.advanceHeightMax = 1400
    vhea.minTopSideBearing = 0
    vhea.minBottomSideBearing = 0
    vhea.yMaxExtent = 1400
    vhea.caretSlopeRise, vhea.caretSlopeRun = 0, 1
    vhea.caretOffset = 0
    vhea.reserved1 = vhea.reserved2 = 0
    vhea.reserved3 = vhea.reserved4 = 0
    vhea.metricDataFormat = 0
    vhea.numberOfVMetrics = 3
    font['vhea'] = vhea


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


def build_file(td, mutate):
    font = make_font(td, mutate)
    path = str(Path(td) / 'in.ttf')
    font.save(path)
    return path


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

    def drop(*tags):
        def mutate(font):
            for tag in tags:
                del font[tag]
        return mutate

    def entity_none(tag):
        def mutate(font):
            font.tables[tag] = None
        return mutate

    # 欠落形: cmap・glyf 単独と両方欠落は全入口で必須文面。
    # (是正前は cmap 欠落を plan_bases が受理し、cmap・glyf
    # 欠落で program_from_source が未捕捉 KeyError)
    for label, mutate, needle in (
            ('cmap欠落', drop('cmap'), '必須テーブル cmap がない'),
            ('glyf欠落', drop('glyf'), '必須テーブル glyf がない'),
            ('cmap+glyf両方欠落', drop('cmap', 'glyf'),
             '必須テーブル cmap がない')):
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate)
                expect_th070(
                    f'{label} 構築形 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # 実体 None 形: 必須8テーブル全て全入口で実体 None 文面。
    # (是正前は hmtx が全入口受理・保存時未捕捉例外、glyf が
    # generate/program で未捕捉 KeyError、他は文面が入口ごとに
    # 異なる TH070)
    for tag in mp.REQUIRED_TABLES:
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, entity_none(tag))
                expect_th070(
                    f'{tag}実体None 構築形 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'必須テーブル {tag} の実体が None')
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, entity_none('hmtx'))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('hmtx実体None -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     '必須テーブル hmtx の実体が None')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['hmtx'] is None)
    # reader が残る形も同一境界 (削除形・実体 None 形とも)。
    for label, mutate, needle in (
            ('cmap欠落', drop('cmap'), '必須テーブル cmap がない'),
            ('glyf欠落', drop('glyf'), '必須テーブル glyf がない'),
            ('cmap実体None', entity_none('cmap'),
             '必須テーブル cmap の実体が None'),
            ('hmtx実体None', entity_none('hmtx'),
             '必須テーブル hmtx の実体が None'),
            ('head実体None', entity_none('head'),
             '必須テーブル head の実体が None')):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, mutate, constructed=False)
                expect_th070(
                    f'{label} reader残存 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # lazy 形 (ファイルから削除して保存し lazy で読む) も
    # 同一境界である。
    for label, mutate, needle in (
            ('cmap欠落', drop('cmap'), '必須テーブル cmap がない'),
            ('glyf欠落', drop('glyf'), '必須テーブル glyf がない')):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                path = build_file(td, mutate)
                font = TTFont(path, lazy=True,
                              recalcBBoxes=False)
                _order = font.getGlyphOrder()
                expect_th070(
                    f'{label} lazy -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    # lazy 入力へ実体 None を置いた形 (reader 残存) も止める。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        for tag in ('cmap', 'hmtx', 'glyf'):
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            font.tables[tag] = None
            expect_th070(
                f'{tag}実体None lazy -> plan_bases TH070',
                lambda font=font: mp.plan_bases(
                    font, mp.ModifyConfig(), False),
                f'必須テーブル {tag} の実体が None')
    # ファイル入口は従来どおり TH070 (文面も従来どおり)。
    for label, mutate, needle in (
            ('cmap欠落', drop('cmap'), '必須テーブル cmap がない'),
            ('glyf欠落', drop('glyf'), '必須テーブル glyf がない')):
        with tempfile.TemporaryDirectory() as td:
            path = build_file(td, mutate)
            expect_th070(f'{label} -> open_input TH070',
                         lambda path=path: mp.open_input(path),
                         needle)
            out = str(Path(td) / 'out.ttf')
            expect_th070(f'{label} -> modify_file TH070',
                         lambda path=path, out=out: mp.modify_file(
                             path, out, mp.ModifyConfig(),
                             mp.Payload()),
                         needle)
            check(f'{label} modify_file 拒否で出力ファイルなし',
                  not Path(out).exists())
    # 既存診断の優先順: cmap 欠落 + vhea のみでは、対判定が
    # 先に立つ入口 (plan/generate/program) は対文面、
    # 必須検査が冒頭の入口 (make/apply) は必須文面である。
    def cmap_and_pair_bad(font):
        add_vhea(font)
        del font['cmap']
    for entry_label, entry, needle in (
            ('plan_bases', entries[0][1],
             'vhea テーブルはあるが対の vmtx'),
            ('make_plan', entries[1][1],
             '必須テーブル cmap がない'),
            ('generate_payload', entries[3][1],
             'vhea テーブルはあるが対の vmtx'),
            ('program_from_source', entries[4][1],
             'vhea テーブルはあるが対の vmtx')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, cmap_and_pair_bad)
            expect_th070(
                f'cmap欠落+vheaのみ -> {entry_label} は'
                '既存優先順',
                lambda font=font, entry=entry: entry(font),
                needle)
    # hhea/hmtx 欠落の対文面は従来どおり (compiler101 維持)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('hmtx'))
        expect_th070('hmtx欠落 -> plan_bases は対文面 (維持)',
                     lambda: mp.plan_bases(
                         font, mp.ModifyConfig(), False),
                     'hhea テーブルはあるが対の hmtx')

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
        mp._check_required_tables(font)
        mp._check_required_tables(font, entities_only=True)
        # getGlyphOrder が maxp/post を実体化するため、それ以外
        # の必須テーブルが未実体化のままであることを見る。
        check('lazy 未実体化 -> 本判定受理・必須テーブル未実体化',
              all(tag not in font.tables
                  for tag in mp.REQUIRED_TABLES
                  if tag not in ('maxp', 'post')))
        check('lazy 正常形 -> plan_bases 受理・cmap/hmtx未実体化',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None
              and 'cmap' not in font.tables
              and 'hmtx' not in font.tables)
    # stub 形: 辞書形は値 None が存在を表す既存境界を維持し、
    # tables 形の実体 None・欠落は TH070 である。
    check('stub 辞書形 全必須あり (値None) -> 本判定受理 (維持)',
          mp._check_required_tables(
              {tag: None for tag in mp.REQUIRED_TABLES}) is None)
    expect_th070('stub 辞書形 cmap欠落 -> 本判定 TH070',
                 lambda: mp._check_required_tables(
                     {tag: None for tag in mp.REQUIRED_TABLES
                      if tag != 'cmap'}),
                 '必須テーブル cmap がない')
    expect_th070('stub tables形 hmtx実体None -> 本判定 TH070',
                 lambda: mp._check_required_tables(SimpleNamespace(
                     tables={tag: (None if tag == 'hmtx'
                                   else object())
                             for tag in mp.REQUIRED_TABLES})),
                 '必須テーブル hmtx の実体が None')
    check('stub tables形 全必須実体あり -> 本判定受理',
          mp._check_required_tables(SimpleNamespace(
              tables={tag: object()
                      for tag in mp.REQUIRED_TABLES})) is None)
    # 輪郭抽出の対象限定受理は維持する (cmap 欠落でも輪郭は
    # 読める。cap_height_ref の cmap/glyf 欠落 KeyError は
    # 残FAILとして報告に明記する)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, drop('cmap'))
        check('cmap欠落 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, lambda f: None)
        check('正常形 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)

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
        mp._check_required_tables(font)
        check(f'{label} 必須本判定・plan_bases 受理',
              'cmap' not in font.tables
              and 'hmtx' not in font.tables
              and mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    # glyf/loca を持たないカラー絵文字は従来から非対応であり、
    # 本判定でも glyf 欠落 TH070 である (誤拒否ではない)。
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


if __name__ == "__main__":
    raise SystemExit(main())
