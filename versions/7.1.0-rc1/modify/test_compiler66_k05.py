#!/usr/bin/env python3
"""compiler66: 残FAIL縮小 (系統A)。

他の必須テーブル (head/maxp/cmap/glyf/loca/post) の直接
TTFont 検証。compiler64/65 は hhea/hmtx の片方欠落・両方
欠落を TH070 としたが、他の必須テーブルはファイル経路
(open_input の必須テーブル検査) でしか検証されていなかった。
実測 (是正前): open_input を経ない直接 TTFont (lazy・
実体化済みとも) では cmap/post 欠落が make_plan・
apply_modify を素通りし、必須テーブルを欠いた出力が黙って
生成された (安全側でない既存受理)。head/maxp/glyf/loca
欠落は make_plan 内で未捕捉 KeyError となった。

是正は、必須テーブル全般 (REQUIRED_TABLES) の欠落を、
欠けた内容が他のテーブルから一意に定まらず修復できない
ため構造として読めない入力として TH070 で止めることである
(仕様5.7.1節の loca 切断・glyf 切断、compiler62〜65 と
同扱い。新規診断コードなし)。判定は open_input・
make_plan・apply_modify 冒頭の全入口で行い、make_plan 後に
削除された形や make_plan を経ない直接 apply_modify でも
部分変更前に止める。有無の判定は lazy テーブルを実体化
せず、正常入力の生成バイトは不変である。両方とも無い
vhea/vmtx は垂直メトリクスなしの正常形として不変。

残FAIL: 実体化済み metrics 辞書のグリフ欠落 (未捕捉
KeyError)、生バイト列が読めない形の hhea/vhea 宣言・
長さ、末尾余分バイト自体、必須テーブルが存在するが
内容が構造不正な形の全般検証 (個別是正済みの範囲を除く)、
後方ジャンプ越し保持状態、上界証明不能な動的添字/点番号、
非単点 FDEF ID、CVT 規範の本文明記、注釈なし素通り
(意図的維持)、UNINTEGRATED 3件。失敗は FAIL 明示・
非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_BI = '/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf'
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
OTHER = ('head', 'maxp', 'cmap', 'glyf', 'loca', 'post')
METRICS = {'.notdef': (1024, 100), 'H': (1000, 100),
           'A': (1000, 100)}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    rect = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
    fullfont.make(path, [('H', 0x48, rect), ('A', 0x41, rect)],
                  [1000, 1000], lsbs=[100, 100])


def drop_tables(path, tags):
    f = TTFont(path, recalcBBoxes=False)
    for tag in tags:
        del f[tag]
    f.save(path)


def expect_file_th070(label, tags, run):
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)
        drop_tables(base, tags)
        try:
            run(base, out)
            check(label, False, '(受理された)')
        except mp.ModifyError as e:
            check(label, e.code == mp.TH070
                  and not Path(out).exists(),
                  f"({e.code}: {e.message})")
        except Exception as e:  # 未捕捉例外は FAIL として明示
            check(label, False,
                  f'(未捕捉 {type(e).__name__}: {e})')


def align(base, out, **kw):
    srcmod.modify_source(base, out, mp.ModifyConfig(**kw),
                         GLYPH_SRC)


def direct_make_plan_th070(label, font, tag):
    before = set(font.keys())
    try:
        mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
        check(label, False, '(受理された)')
    except mp.ModifyError as e:
        check(label, e.code == mp.TH070 and tag in e.message
              and set(font.keys()) == before,
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def main() -> int:
    # --- ファイル経路は従来から TH070 (維持) ---
    for tag in OTHER:
        expect_file_th070(f'ファイル経路 {tag}欠落 -> TH070',
                          (tag,), align)
    # チェックサム不一致の明示許可でも構造破損は継続しない。
    expect_file_th070(
        'cmap欠落 + allow_checksum_mismatch -> TH070',
        ('cmap',),
        lambda b, o: align(b, o, allow_checksum_mismatch=True))
    expect_file_th070(
        'post欠落 + 直接Payload metrics -> TH070',
        ('post',),
        lambda b, o: mp.modify_file(
            b, o, mp.ModifyConfig(),
            mp.Payload(metrics={1: (1600, 100)})))

    # --- 直接 TTFont (lazy): make_plan 冒頭で TH070 ---
    # 是正前は cmap/post が素通りして欠落出力が生成され、
    # head/maxp/glyf/loca は未捕捉 KeyError だった。
    for tag in OTHER:
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            drop_tables(base, (tag,))
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            direct_make_plan_th070(
                f'直接TTFont(lazy) {tag}欠落 -> TH070', font, tag)
    # --- 直接 TTFont (実体化済みで削除) でも TH070 ---
    for tag in OTHER:
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, recalcBBoxes=False)
            del font[tag]
            direct_make_plan_th070(
                f'直接TTFont(実体化済み) {tag}欠落 -> TH070',
                font, tag)

    # --- make_plan 後に削除 / make_plan 迂回でも apply で止まる ---
    for tag in ('head', 'cmap', 'post'):
        with tempfile.TemporaryDirectory() as td:
            base = str(Path(td) / 'base.ttf')
            build_base(base)
            font = TTFont(base, lazy=True, recalcBBoxes=False)
            cfg = mp.ModifyConfig()
            payload = mp.Payload()
            plan = mp.make_plan(font, cfg, payload)
            del font[tag]
            before = set(font.keys())
            try:
                mp.apply_modify(font, cfg, payload, plan)
                check(f'make_plan後 {tag}削除 -> apply TH070',
                      False, '(受理された)')
            except mp.ModifyError as e:
                check(f'make_plan後 {tag}削除 -> apply TH070',
                      e.code == mp.TH070 and tag in e.message
                      and set(font.keys()) == before,
                      f"({e.code}: {e.message})")
            except Exception as e:
                check(f'make_plan後 {tag}削除 -> apply TH070',
                      False,
                      f'(未捕捉 {type(e).__name__}: {e})')

    # 複数欠落は REQUIRED_TABLES の順で最初の欠落を報告する
    # (ファイル経路の従来メッセージと同一)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        drop_tables(base, ('head', 'cmap'))
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_make_plan_th070('直接TTFont head+cmap欠落 -> head',
                               font, 'head')
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        drop_tables(base, ('cmap', 'post'))
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_make_plan_th070('直接TTFont cmap+post欠落 -> cmap',
                               font, 'cmap')

    # compiler64/65 の維持: h対両方なしは make_plan 冒頭で
    # TH070 (従来 apply 冒頭から前倒し。計上強化方向)。
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        build_base(base)
        drop_tables(base, ('hhea', 'hmtx'))
        font = TTFont(base, lazy=True, recalcBBoxes=False)
        direct_make_plan_th070('h対両方なし -> TH070 維持',
                               font, 'hhea')

    # --- stub 単体: 全必須ありは不変、欠落は TH070 ---
    full = {tag: None for tag in mp.REQUIRED_TABLES}
    try:
        mp._check_required_tables(full)
        check('stub 全必須テーブルあり -> 不変', True)
    except Exception as e:
        check('stub 全必須テーブルあり -> 不変', False,
              f'({type(e).__name__}: {e})')
    for tag in OTHER:
        stub = {t: None for t in mp.REQUIRED_TABLES if t != tag}
        try:
            mp._check_required_tables(stub)
            check(f'stub {tag}欠落 -> TH070', False, '(受理)')
        except mp.ModifyError as e:
            check(f'stub {tag}欠落 -> TH070',
                  e.code == mp.TH070 and tag in e.message,
                  f"({e.code})")

    # --- 正常入力は不変 ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        out = str(Path(td) / 'o.ttf')
        build_base(base)  # v対両方なしは正常
        align(base, out)
        f = TTFont(out, recalcBBoxes=False)
        check('正常入力 -> 全必須テーブルあり・metrics不変',
              all(tag in f for tag in mp.REQUIRED_TABLES)
              and 'vhea' not in f and 'vmtx' not in f
              and dict(f['hmtx'].metrics) == METRICS)
    # 実フォント: 検査で lazy テーブルを実体化しない。
    for label, path in (('DejaVuSans', DEJAVU),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoSans-BoldItalic', NOTO_BI),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 実体化なし (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        before = {t: font.tables.get(t) is None
                  for t in mp.REQUIRED_TABLES}
        mp._check_required_tables(font)
        after = {t: font.tables.get(t) is None
                 for t in mp.REQUIRED_TABLES}
        check(f'{label} 必須検査で実体化なし',
              before == after and all(before.values()))

    # --- 分類不変形のハッシュ一致 (compiler40/41 ピン) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone単独SHP1不変',
          r.codes == [] and got_hash.startswith('a3b67c187929913b'),
          f"({r.codes}, {got_hash[:12]}…)")
    r = fullpath.compile_source(f'glyph("A") {{ {ALIGN} }}')
    got_hash = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check('font_bytes: Standalone Alignのみ不変',
          r.codes == [] and got_hash.startswith('9d2643200f39f2b7'),
          f"({r.codes}, {got_hash[:12]}…)")
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(
            DEJAVU, out, mp.ModifyConfig(),
            f'glyph("H") {{ {SHP1} {MALIGN} }}')
        got_hash = hashlib.sha256(Path(out).read_bytes()).hexdigest()
        check('Modify既定SHP1: 出力バイト不変',
              got_hash.startswith('53c105f0ba31503a'),
              f"({got_hash[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
