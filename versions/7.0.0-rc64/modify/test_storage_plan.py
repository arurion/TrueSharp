#!/usr/bin/env python3
"""Modify BaseStorage オフセット付き正規 Storage 単一割当計画テスト。

D03/E01 残件: Modify 生成経路が単一割当計画 (予約/prep大域/
scratch+shadow/大域tape/グリフ共有エフェメラル/統一フレーム、
BaseStorage オフセット、TH101/TH113 境界、maxStorage) を消費する
ことを検証する。既存スロット非踏み、境界±1、実フォント両ビルド、
宣言 (計画) と実生成の一致を含む。shadow 同一性・不動点・RS[]・
FDEF/CVT/命令長・stab 会計の詳細は test_d03_shadow_modify.py。

失敗は FAIL 明示・非0終了。acceptance 見出しへは算入しない。
GA・凍結宣言ではない。ftruncnt32 は範囲外 (本テストでは扱わない)。
"""
from __future__ import annotations

import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
import storage_plan as splan
import vtlib
from fontTools.ttLib import TTFont

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
ALIGN_OPS = [("align", ("stem", "Leftmost")),
             ("align", ("stem", "Rightmost")),
             ("align", ("edge", "Baseline"))]
ASM_SHIFT = bytes([0xB1, 3, 64, 0x38])  # PUSHB[2] 3,64; SHPIX[]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name, code, fn):
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except splan.PlanError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def run_gid(path, gid=43, ppem=32, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched"
                      / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def checksum_ok(path):
    data = Path(path).read_bytes()
    padded = data + b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(padded), 4):
        total = (total + struct.unpack(">I", padded[i:i + 4])[0]) \
            & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def make_synthetic(path):
    """既存命令なしの最小フォント (Replace / TH101 境界用)。"""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder([".notdef", "H"])
    fb.setupCharacterMap({0x48: "H"})
    pen = TTGlyphPen(None)
    pen.moveTo((200, 0)); pen.lineTo((200, 1400)); pen.lineTo((400, 1400))
    pen.lineTo((400, 0)); pen.closePath()
    pen.moveTo((800, 0)); pen.lineTo((800, 1400)); pen.lineTo((1000, 1400))
    pen.lineTo((1000, 0)); pen.closePath()
    pen2 = TTGlyphPen(None)
    pen2.moveTo((0, 0)); pen2.lineTo((0, 700)); pen2.lineTo((500, 700))
    pen2.lineTo((500, 0)); pen2.closePath()
    fb.setupGlyf({".notdef": pen2.glyph(), "H": pen.glyph()})
    fb.setupHorizontalMetrics({".notdef": (500, 0), "H": (1200, 200)})
    fb.setupHorizontalHeader(ascent=1600, descent=-400)
    fb.setupNameTable({"familyName": "Synth", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    fb.save(str(path))


# --- 計画単体 ----------------------------------------------------------------

def test_plan_unit():
    # 領域順・グリフ重ね・フレーム干渉・shadow・scratch 需要
    prep = [('decl', 'g', ('call', 'outer', [('lit', 80), ('lit', 1)])),
            ('decl', 'h', ('call', 'sib', [('lit', 1)])),
            ('raw', ASM_SHIFT)]
    glyphs = [
        {'scalar_stmts': [('decl', 'x', ('lit', 1)),
                          ('tape', 'a', 10)],
         'stab': None, 'npts': 0, 'needs_shift': False},
        {'scalar_stmts': [('tape', 'b', 4)],
         'stab': None, 'npts': 0, 'needs_shift': True},
    ]
    functions = {
        'outer': {'params': ['a', 'b'], 'body': [
            ('decl', 'c', ('call', 'inner', [('var', 'a')])),
            ('return', ('bin', '+', ('var', 'c'), ('var', 'b')))]},
        'inner': {'params': ['x'], 'body': [
            ('decl', 'y', ('bin', '/', ('var', 'x'), ('lit', 2))),
            ('return', ('bin', '+', ('var', 'y'), ('lit', 1)))]},
        'sib': {'params': ['p'], 'body': [
            ('decl', 'q', ('bin', '+', ('var', 'p'), ('lit', 100))),
            ('return', ('var', 'q'))]},
    }
    plan = splan.build_plan(
        base_storage=153, prep_stmts=prep, top_tapes=[('t', 4)],
        glyphs=glyphs, functions=functions,
        helpers=['tdiv_pos', 'signed_tdiv'],
        helper_sizes={'tdiv_pos': 8, 'signed_tdiv': 9},
        helper_deps={'tdiv_pos': (), 'signed_tdiv': ('tdiv_pos',)})
    sizes = plan.region_sizes()
    check("計画 領域サイズ", sizes == {
        'reserved': 0, 'stab_host': 0, 'prep_globals': 2,
        'prep_scratch': 1, 'shadow': 0, 'global_tape': 4,
        'glyph_ephemeral': 11, 'frame': 22}, f"({sizes})")
    starts = [plan.regions[k][0] for k in (
        'reserved', 'stab_host', 'prep_globals', 'prep_scratch',
        'shadow', 'global_tape', 'glyph_ephemeral', 'frame')]
    check("計画 領域順・BaseStorage開始",
          starts == sorted(starts) and starts[0] == 153, f"({starts})")
    # shadow は asm 有無ではなくグリフ文脈の大域書込み同一性で決まる。
    # 本ケースはグリフが大域へ書かないため shadow=0 (旧: asm ありで2)。
    check("計画 総量", plan.new_storage == 40
          and plan.total_storage == 193
          and plan.standalone_total == 41,
          f"(new={plan.new_storage} total={plan.total_storage} "
          f"standalone={plan.standalone_total})")
    # グリフ重ね: a (10) と b (4) は同一エフェメラル基底を共有し、
    # 合計ではなく最大 (ローカル1+tape10=11) で数える
    check("計画 グリフ一時重ね",
          plan.tape_map[('glyph:0', 'a')][0]
          == plan.tape_map[('glyph:1', 'b')][0]
          and plan.glyph_ephemeral == 11
          and plan.glyph_sizes == {0: 11, 1: 5},
          f"(sizes={plan.glyph_sizes})")
    # フレーム干渉: 兄弟 outer/sib は共有、連鎖 inner は outer の後ろ、
    # ヘルパは呼出元フレームの後ろ
    off = plan.frame_offsets
    check("計画 フレーム干渉",
          off[('fn', 'outer')] == 0 and off[('fn', 'sib')] == 0
          and off[('fn', 'inner')] == 3
          and off[('helper', 'signed_tdiv')] == 5
          and off[('helper', 'tdiv_pos')] == 14
          and plan.frame_size == 22, f"({off})")
    check("計画 大域スロット", plan.slot_map[('main', 'g')] == 153
          and plan.slot_map[('main', 'h')] == 154
          and plan.shadow_base is None and plan.shadow_size == 0
          and plan.shadow_targets == [])

    # BaseStorage=0 では予約1、stab relocate 確保は不可
    plan0 = splan.build_plan(
        base_storage=0, prep_stmts=[], top_tapes=[], glyphs=[],
        functions={}, helpers=[], helper_sizes={}, helper_deps={})
    check("計画 BaseStorage=0 予約", plan0.new_storage == 1
          and plan0.total_storage == 1 and plan0.standalone_total == 1)
    expect_error("計画 BaseStorage=0 stab確保はTH073", "TH073",
                 lambda: splan.build_plan(
                     base_storage=0, prep_stmts=[], top_tapes=[], glyphs=[],
                     functions={}, helpers=[], helper_sizes={},
                     helper_deps={}, stab_reserve=1))
    # stab relocate: 割当範囲先頭に専用1
    planr = splan.build_plan(
        base_storage=153, prep_stmts=[('decl', 'g', ('lit', 1))],
        top_tapes=[], glyphs=[], functions={}, helpers=[],
        helper_sizes={}, helper_deps={}, stab_reserve=1)
    check("計画 stab relocate 先頭確保",
          planr.regions['stab_host'] == (153, 1)
          and planr.slot_map[('main', 'g')] == 154
          and planr.standalone_total == planr.new_storage,
          f"({planr.regions})")
    # 敵対的入力
    expect_error("計画 再帰はTH019", "TH019", lambda: splan.build_plan(
        base_storage=0, prep_stmts=[], top_tapes=[], glyphs=[],
        functions={'f': {'params': [], 'body': [
            ('return', ('call', 'f', []))]}},
        helpers=[], helper_sizes={}, helper_deps={}))
    expect_error("計画 未定義呼出はTH073", "TH073",
                 lambda: splan.build_plan(
                     base_storage=0,
                     prep_stmts=[('decl', 'g', ('call', 'nope', []))],
                     top_tapes=[], glyphs=[], functions={}, helpers=[],
                     helper_sizes={}, helper_deps={}))
    expect_error("計画 大域tape同名再宣言はTH073", "TH073",
                 lambda: splan.build_plan(
                     base_storage=0, prep_stmts=[], top_tapes=[('t', 4)],
                     glyphs=[{'scalar_stmts': [('tape', 't', 4)],
                              'stab': None, 'npts': 0,
                              'needs_shift': False}],
                     functions={}, helpers=[], helper_sizes={},
                     helper_deps={}))
    expect_error("計画 tape長65535はTH073", "TH073",
                 lambda: splan.build_plan(
                     base_storage=0, prep_stmts=[],
                     top_tapes=[('t', 65535)], glyphs=[], functions={},
                     helpers=[], helper_sizes={}, helper_deps={}))


# --- 実生成との一致・実フォント両ビルド ---------------------------------------

def representative_program():
    return gen.Program(
        glyphs=[gen.GlyphProgram(unicode_cp=0x48, ops=list(ALIGN_OPS),
                                 scalar_stmts=[
            ('decl', 'x', ('bin', '-', ('bin', '+',
                                        ('tread', 't', ('lit', 0)),
                                        ('var', 'h')), ('lit', 101))),
            ('if', ('bin', '==', ('var', 'x'), ('lit', 42)),
             [('raw', ASM_SHIFT)], None)])],
        functions={
            'outer': {'params': ['a', 'b'], 'body': [
                ('decl', 'c', ('call', 'inner', [('var', 'a')])),
                ('return', ('bin', '+', ('var', 'c'), ('var', 'b')))]},
            'inner': {'params': ['x'], 'body': [
                ('decl', 'y', ('bin', '/', ('var', 'x'), ('lit', 2))),
                ('return', ('bin', '+', ('var', 'y'), ('lit', 1)))]},
            'sib': {'params': ['p'], 'body': [
                ('decl', 'q', ('bin', '+', ('var', 'p'), ('lit', 100))),
                ('return', ('var', 'q'))]},
        },
        prep_stmts=[
            ('decl', 'g', ('call', 'outer', [('lit', 80), ('lit', 1)])),
            ('decl', 'h', ('call', 'sib', [('lit', 1)])),
            ('twrite', 't', ('lit', 0), ('var', 'g'))],
        top_tapes=[('t', 4)])


def test_representative(tmp):
    src = tmp / "rep-in.ttf"
    out = tmp / "rep-out.ttf"
    base_out = tmp / "rep-base.ttf"
    shutil.copy(DEJAVU, src)
    generated = gen.modify_generated(
        src, out, mp.ModifyConfig(mode="keep-append"),
        representative_program())
    gen.modify_generated(
        src, base_out, mp.ModifyConfig(mode="keep-append"),
        gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(ALIGN_OPS))]))
    plan = generated.storage_plan
    # グリフは大域/tape を読むだけ (書込みなし) ため shadow=0。
    # 旧規則 (asm ありで大域数ぶん) では new=32/total=185 だった。
    check("代表 計画申告=実生成 new_storage",
          generated.payload.new_storage == plan.new_storage == 30
          and plan.total_storage == 183
          and plan.shadow_size == 0
          and plan.restore_glyphs == [0],
          f"(new={generated.payload.new_storage} regions="
          f"{plan.region_sizes()})")
    check("代表 領域サイズ独立再計算",
          sum(plan.region_sizes().values()) == plan.new_storage)
    check("代表 使用スロット既存非踏み",
          generated.used_slots
          and min(generated.used_slots) >= 153
          and max(generated.used_slots) < plan.total_storage,
          f"(used={sorted(generated.used_slots)})")
    scanned = set()
    for chunk in [generated.payload.fpgm, generated.payload.prep,
                  *generated.payload.glyph_instr.values()]:
        scanned |= gen.scan_storage_slots(chunk)
    check("代表 バイトコード即値スロット計画範囲内",
          scanned and all(153 <= s < plan.total_storage for s in scanned),
          f"(scanned={sorted(scanned)})")
    fout = TTFont(out)
    check("代表 maxStorage厳密一致",
          fout["maxp"].maxStorage == plan.total_storage == 183,
          f"(maxStorage={fout['maxp'].maxStorage})")
    check("代表 チェックサム", checksum_ok(out))
    gid = generated.glyph_gids[0x48]
    for binary in ("ftrun", "ftrun2121"):
        d0 = run_gid(base_out, gid, binary=binary)
        d1 = run_gid(out, gid, binary=binary)
        dx = d1["pts"][3][0] - d0["pts"][3][0]
        check(f"代表 {binary} 大域/tape/フレーム経由で pt3 +64",
              d1["err"] == 0 and dx == 64, f"(err={d1['err']} dx={dx})")

    # Noto (UPEM1000, BaseStorage=252) でも計画・両ビルド受理
    if Path(NOTO).exists():
        nout = tmp / "rep-noto.ttf"
        ng = gen.modify_generated(
            NOTO, nout, mp.ModifyConfig(mode="keep-append"),
            representative_program())
        check("代表 Noto BaseStorageオフセット",
              ng.plan.base_storage == 252
              and ng.storage_plan.total_storage == 252 + 30
              and TTFont(nout)["maxp"].maxStorage == 282
              and min(ng.used_slots) >= 252,
              f"(total={ng.storage_plan.total_storage})")
        for binary in ("ftrun", "ftrun2121"):
            d = run_gid(nout, ng.glyph_gids[0x48], binary=binary)
            check(f"代表 Noto {binary} 受理", d["err"] == 0,
                  f"(err={d['err']})")


def test_overlay_and_tape_init(tmp):
    # 2グリフの tape は重ねられ、合計ではなく最大で数える。
    # tape 長20 の初期化ループ (カウンタスロットなし) も実行確認。
    prog = gen.Program(glyphs=[
        gen.GlyphProgram(unicode_cp=0x48, ops=list(ALIGN_OPS),
                         scalar_stmts=[
            ('tape', 'a', 20),
            ('decl', 's', ('lit', 0)),
            ('decl', 'i', ('lit', 0)),
            ('while', ('bin', '<', ('var', 'i'), ('lit', 20)), [
                ('twrite', 'a', ('var', 'i'), ('var', 'i')),
                ('assign', 's', ('bin', '+', ('var', 's'),
                                 ('tread', 'a', ('var', 'i')))),
                ('assign', 'i', ('bin', '+', ('var', 'i'), ('lit', 1)))]),
            ('if', ('bin', '==', ('var', 's'), ('lit', 190)),
             [('raw', ASM_SHIFT)], None)]),
        gen.GlyphProgram(unicode_cp=0x41, ops=[
            ("align", ("edge", "Baseline"))], ignore_dof=True,
            scalar_stmts=[('tape', 'b', 4),
                          ('twrite', 'b', ('lit', 0), ('lit', 7))]),
    ])
    out = tmp / "overlay-out.ttf"
    base_out = tmp / "overlay-base.ttf"
    generated = gen.modify_generated(
        DEJAVU, out, mp.ModifyConfig(mode="keep-append"), prog)
    gen.modify_generated(
        DEJAVU, base_out, mp.ModifyConfig(mode="keep-append"),
        gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(ALIGN_OPS))]))
    plan = generated.storage_plan
    check("重ね グリフ一時=最大",
          plan.glyph_ephemeral == 22  # s,i + tape20 (b の4と合計しない)
          and plan.tape_map[('glyph:0', 'a')][0]
          == plan.tape_map[('glyph:1', 'b')][0] + 2,
          f"(eph={plan.glyph_ephemeral} sizes={plan.glyph_sizes})")
    gid = generated.glyph_gids[0x48]
    for binary in ("ftrun", "ftrun2121"):
        d0 = run_gid(base_out, gid, binary=binary)
        d1 = run_gid(out, gid, binary=binary)
        dx = d1["pts"][3][0] - d0["pts"][3][0]
        check(f"重ね {binary} tape20初期化+合計で pt3 +64",
              d1["err"] == 0 and dx == 64, f"(err={d1['err']} dx={dx})")


def test_source_dead_and_global(tmp):
    # ソース経路: Dead 関数は出力・割当対象外、prep 大域はグリフと共有
    dead_locals = ' '.join(f'var v{i}: int = p + {i};' for i in range(30))
    src = (
        'fpgm { fn dead(p: int) -> int { ' + dead_locals
        + ' return p / 2 + v29; }'
        ' fn dbl(p: int) -> int { return p * 2; } }'
        'prep { var g: int = dbl(21); }'
        'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
        ' Baseline.AlignToGrid();'
        ' compute { var x: int = g;'
        '   if (x == 42) { unsafe(AllowStackGlitch) {'
        '     asm { PUSHB[1] 3, 64; SHPIX[]; } } } } }')
    out = tmp / "dead-out.ttf"
    base_out = tmp / "dead-base.ttf"
    generated = srcmod.modify_source(
        DEJAVU, out, mp.ModifyConfig(), src)
    srcmod.modify_source(
        DEJAVU, base_out, mp.ModifyConfig(),
        'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
        'Baseline.AlignToGrid(); }')
    plan = generated.storage_plan
    check("ソース Dead関数非割当",
          generated.payload.new_functions == 1
          and generated.helpers == []
          and plan.new_storage < 100,
          f"(fn={generated.payload.new_functions} "
          f"new_storage={plan.new_storage} regions={plan.region_sizes()})")
    gid = generated.glyph_gids[0x48]
    for binary in ("ftrun", "ftrun2121"):
        d0 = run_gid(base_out, gid, binary=binary)
        d1 = run_gid(out, gid, binary=binary)
        dx = d1["pts"][3][0] - d0["pts"][3][0]
        check(f"ソース {binary} prep大域共有で pt3 +64",
              d1["err"] == 0 and dx == 64, f"(err={d1['err']} dx={dx})")


def test_adversarial(tmp):
    font = mp.open_input(DEJAVU)
    # asm 生バイト列が既存スロット5へ WS/RS する場合は TH116 で止める。
    # 旧期待 TH073 は、既存スロット書込みを TH116 とする仕様是正に
    # 合わせて変更した (生成後照合の既存スロット参照も TH116)。
    for name, raw in (("asm WS既存スロット", bytes([0xB1, 5, 1, 0x42])),
                      ("asm RS既存スロット", bytes([0xB0, 5, 0x43]))):
        prog = gen.Program(glyphs=[gen.GlyphProgram(
            0x48, ops=list(ALIGN_OPS), scalar_stmts=[('raw', raw)])])
        expect_error(name + "はTH116", "TH116",
                     lambda prog=prog: gen.generate_payload(
                         font, mp.ModifyConfig(), prog))
    # 未宣言 tape 参照は計画外要求として止める
    prog = gen.Program(glyphs=[gen.GlyphProgram(
        0x48, ops=list(ALIGN_OPS),
        scalar_stmts=[('decl', 'x', ('tread', 'nope', ('lit', 0)))])])
    expect_error("未宣言tape参照はTH073", "TH073",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(), prog))


# --- TH101 / TH113 境界±1 -----------------------------------------------------

def test_boundaries(tmp):
    font = mp.open_input(DEJAVU)  # BaseStorage=153
    # Keep+Append: 大域 tape + prep大域1 で総量ちょうど65535は受理、
    # +1 は TH113 (standalone 相当は上限内)
    def keep_prog(tape_len):
        return gen.Program(
            glyphs=[gen.GlyphProgram(0x48, ops=list(ALIGN_OPS))],
            prep_stmts=[('decl', 'g', ('lit', 1))],
            top_tapes=[('t', tape_len)])
    g = gen.generate_payload(font, mp.ModifyConfig(), keep_prog(65381))
    check("境界 TH113 総量65535受理",
          g.storage_plan.total_storage == 65535
          and g.payload.new_storage == 65535 - 153,
          f"(total={g.storage_plan.total_storage})")
    out = tmp / "boundary-out.ttf"
    gen.modify_generated(DEJAVU, out, mp.ModifyConfig(), keep_prog(65381))
    check("境界 TH113 maxStorage=65535",
          TTFont(out)["maxp"].maxStorage == 65535 and checksum_ok(out))
    expect_error("境界 TH113 総量65536はTH113", "TH113",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(), keep_prog(65382)))

    # Replace (合成フォント, BaseStorage=0): 予約1+大域1+tape で
    # standalone 総量ちょうど65535は受理、+1 は TH101
    synth = tmp / "synth.ttf"
    make_synthetic(synth)
    sfont = mp.open_input(synth)

    def replace_prog(tape_len):
        return gen.Program(
            glyphs=[gen.GlyphProgram(0x48, ops=list(ALIGN_OPS))],
            prep_stmts=[('decl', 'g', ('lit', 1))],
            top_tapes=[('t', tape_len)])
    g2 = gen.generate_payload(
        sfont, mp.ModifyConfig(mode="replace"), replace_prog(65533))
    check("境界 TH101 総量65535受理",
          g2.storage_plan.total_storage == 65535
          and g2.storage_plan.standalone_total == 65535
          and g2.payload.new_storage == 65535,
          f"(total={g2.storage_plan.total_storage})")
    expect_error("境界 TH101 総量65536はTH101", "TH101",
                 lambda: gen.generate_payload(
                     sfont, mp.ModifyConfig(mode="replace"),
                     replace_prog(65534)))
    # Keep+Append でもプログラム自体が超過すれば TH101 が優先する
    expect_error("境界 Keepでも自体超過はTH101", "TH101",
                 lambda: gen.generate_payload(
                     font, mp.ModifyConfig(), keep_prog(65534)))


def main():
    test_plan_unit()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for fn in (test_representative, test_overlay_and_tape_init,
                   test_source_dead_and_global, test_adversarial,
                   test_boundaries):
            try:
                fn(tmp)
            except Exception as e:  # noqa: BLE001
                check(fn.__name__, False,
                      f"(例外 {type(e).__name__}: {e})")
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
