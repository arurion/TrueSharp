#!/usr/bin/env python3
"""D03 shadow 同一性・不動点・RS[]・診断優先・stab 会計テスト (Modify)。

対象:
- G = prep スカラー + 大域 tape 全要素、S は同一性で決まる
  (グリフ文脈の言語書込み / tape 定数・動的添字 / 未知 raw WS[] /
  既知 raw WS[] の G 同一性、asm 無しでも対象、prep のみ到達と
  prep_call のみ到達は除外、直接 API の未到達関数は出力指定の
  ためグリフ文脈)
- shadow サイズ s の不動点探索 (最小有効 s、辞書式最小補完、
  無効時は |R|<=s の最小 s で走査順最初の禁止を TH116)
- raw RS[] 解析 (既知範囲外 TH116、範囲内許可、未知 RS[] は
  復元対象 R の材料)
- ソース経路 asm 静的確定 WS/RS の TH116 優先 (CALL 等は TH073)
- FDEF/CVT/命令長: 自体超過 TH110/TH105/TH111、オフセットのみ
  超過 TH113
- stab 確保量は一律20 (K06 round2: Continuous All並行RNG化で
  フィールドテープ4P廃止) と実使用照合
- 保存は prep 末、復元は R グリフのみ生成列先頭

失敗は FAIL 明示・非0終了。acceptance 見出しへは算入しない。
GA・凍結宣言ではない。
"""
from __future__ import annotations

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

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ALIGN_OPS = [("align", ("stem", "Leftmost")),
             ("align", ("stem", "Rightmost")),
             ("align", ("edge", "Baseline"))]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_error(name, code, fn, contains=None):
    try:
        fn()
    except (mp.ModifyError, splan.PlanError) as e:
        ok = e.code == code and (contains is None or contains in e.message)
        check(name, ok, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def glyph(stmts=None, **kw):
    d = {'scalar_stmts': stmts or [], 'stab': None, 'npts': 0,
         'needs_shift': False}
    d.update(kw)
    return d


def plan(**kw):
    d = dict(base_storage=0,
             prep_stmts=[('decl', 'g', ('lit', 1))],
             top_tapes=[('t', 4)], glyphs=[], functions={},
             helpers=[], helper_sizes={}, helper_deps={})
    d.update(kw)
    return splan.build_plan(**d)


def ws(slot, value=1):
    # PUSHB[2] slot,value; WS[] (slot <= 255 前提)
    return ('raw', bytes([0xB1, slot, value, 0x42]))


def rs(slot):
    # PUSHB[1] slot; RS[]; POP[]
    return ('raw', bytes([0xB0, slot, 0x43, 0x21]))


UNKNOWN_WS = ('raw', bytes([0x4B, 0xB0, 1, 0x42]))   # MPPEM; PUSH 1; WS
UNKNOWN_RS = ('raw', bytes([0x4B, 0x43, 0x21]))      # MPPEM; RS; POP


# --- S 同一性と到達文脈 -------------------------------------------------------

def test_identity():
    # asm 無しグリフ大域書込み + 大域 tape 定数添字
    p = plan(glyphs=[glyph([('assign', 'g', ('lit', 2)),
                            ('twrite', 't', ('lit', 2), ('lit', 9))])])
    check("同一性 asm無し+tape定数添字",
          not p.has_asm and p.shadow_identities == [0, 3]
          and p.shadow_targets == [(1, 2), (6, 3)]
          and p.restore_glyphs == [0],
          f"(S={p.shadow_identities} targets={p.shadow_targets})")
    # tape 動的添字は全要素、定数添字クランプは末尾要素
    p = plan(glyphs=[glyph([('decl', 'x', ('lit', 0)),
                            ('twrite', 't', ('var', 'x'), ('lit', 9))])])
    check("同一性 tape動的添字は全要素",
          p.shadow_identities == [1, 2, 3, 4], f"({p.shadow_identities})")
    p = plan(glyphs=[glyph([('tcompound', 't', ('lit', 99), '+',
                             ('lit', 1))])])
    check("同一性 tape複合代入クランプ",
          p.shadow_identities == [4] and p.restore_glyphs == [0],
          f"({p.shadow_identities})")
    # 読むだけでは S は増えないが復元対象 R には入る
    p = plan(glyphs=[glyph([('decl', 'x', ('var', 'g'))]),
                     glyph([('decl', 'y', ('tread', 't', ('lit', 0)))])])
    check("同一性 読取のみはS空・R入り",
          p.shadow_size == 0 and p.restore_glyphs == [0, 1],
          f"(R={p.restore_glyphs})")

    fn_write = {'f': {'params': [], 'body': [
        ('assign', 'g', ('lit', 3)), ('return', ('lit', 0))]}}
    # グリフ到達可能関数 (推移的) の書込みは対象
    fns = dict(fn_write)
    fns['h'] = {'params': [], 'body': [
        ('return', ('call', 'f', []))]}
    p = plan(glyphs=[glyph([('decl', 'x', ('call', 'h', []))])],
             functions=fns)
    check("到達 グリフ到達可能関数は対象",
          p.shadow_identities == [0] and p.restore_glyphs == [0])
    # prep のみ到達 / prep_call のみ到達 / 未到達 (直接 API 出力指定)
    p = plan(prep_stmts=[('decl', 'g', ('call', 'f', []))],
             glyphs=[glyph([('decl', 'x', ('var', 'g'))])],
             functions=fn_write)
    check("到達 prepのみ到達は除外",
          p.shadow_size == 0 and p.restore_glyphs == [0])
    p = plan(glyphs=[glyph([('decl', 'x', ('var', 'g'))])],
             functions=fn_write, prep_call_name='f')
    check("到達 prep_callのみ到達は除外", p.shadow_size == 0)
    p = plan(glyphs=[glyph([('decl', 'x', ('var', 'g'))])],
             functions=fn_write)
    check("到達 直接API未到達関数はグリフ文脈 (出力指定)",
          p.shadow_identities == [0] and ('fn', 'f') in p.frame_offsets)
    # prep とグリフ双方から到達すればグリフ文脈
    p = plan(prep_stmts=[('decl', 'g', ('call', 'f', []))],
             glyphs=[glyph([('decl', 'x', ('call', 'f', []))])],
             functions=fn_write)
    check("到達 双方到達はグリフ文脈", p.shadow_identities == [0])

    # 未知 raw WS[]: グリフ文脈は G 全体、prep のみは拡大しない
    p = plan(glyphs=[glyph([UNKNOWN_WS])])
    check("未知WS グリフ文脈はG全体",
          p.shadow_identities == [0, 1, 2, 3, 4]
          and p.restore_glyphs == [0])
    p = plan(prep_stmts=[('decl', 'g', ('lit', 1)), UNKNOWN_WS],
             glyphs=[glyph([('decl', 'x', ('var', 'g'))])])
    check("未知WS prepのみは拡大しない", p.shadow_size == 0)
    fn_unknown = {'f': {'params': [], 'body': [
        UNKNOWN_WS, ('return', ('lit', 0))]}}
    p = plan(glyphs=[glyph([('decl', 'x', ('call', 'f', []))])],
             functions=fn_unknown)
    check("未知WS グリフ到達可能関数はG全体",
          p.shadow_identities == [0, 1, 2, 3, 4])
    p = plan(prep_stmts=[('decl', 'g', ('call', 'f', []))],
             glyphs=[glyph()], functions=fn_unknown)
    check("未知WS prepのみ到達関数は拡大しない", p.shadow_size == 0)


# --- 不動点探索 ---------------------------------------------------------------

def test_fixed_point():
    # 既知 WS 4: s=0 では t[2] 必須で |R|>s、s=1 では t[1] に写る
    p = plan(glyphs=[glyph([ws(4)])])
    check("不動点 既知WSの同一性がsで変わる",
          p.shadow_size == 1 and p.shadow_identities == [2]
          and p.shadow_targets == [(4, 2)] and p.restore_glyphs == [0],
          f"(S={p.shadow_identities} targets={p.shadow_targets})")
    # L={g}, 既知 WS 8: s=1,2 は範囲外禁止、s=3 で t[3] 必須となり
    # |R|=2<3 のため辞書式最小補完で t[0] を埋める
    p = plan(glyphs=[glyph([('assign', 'g', ('lit', 2)), ws(8)])])
    check("不動点 最小有効s+辞書式最小補完",
          p.shadow_size == 3 and p.mandatory_shadow == [0]
          and p.shadow_identities == [0, 1, 4]
          and p.shadow_targets == [(1, 2), (5, 3), (8, 4)],
          f"(S={p.shadow_identities} targets={p.shadow_targets})")
    # 既知 WS 2: s=0 では t[0] 必須で |R|>s、s>=1 では shadow 禁止。
    # 有効 s 無し -> |R|<=s の最小 s=1 の禁止を TH116
    expect_error("不動点 有効s無しは最小sの禁止TH116", "TH116",
                 lambda: plan(glyphs=[glyph([ws(2)])]),
                 contains="shadow")
    # 走査順最初の禁止: glyph0 の範囲外が glyph1 の予約より先
    expect_error("不動点 走査順最初の禁止", "TH116",
                 lambda: plan(glyphs=[glyph([ws(200)]),
                                      glyph([ws(0)])]),
                 contains="200")


# --- raw RS[] と WS[] 禁止分類 -------------------------------------------------

def test_raw_rs_and_prohibitions():
    # analyze_raw_access: RS 記録・未知呼出は WS/RS 両方未知
    acc = splan.analyze_raw_access(bytes([0xB0, 5, 0x43, 0xB1, 3, 1, 0x42]))
    check("raw解析 RS/WS記録", acc == [('RS', 5), ('WS', 3)], f"({acc})")
    acc = splan.analyze_raw_access(bytes([0xB0, 0, 0x2B]))  # CALL
    check("raw解析 未知呼出はWS/RS未知",
          acc == [('WS', None), ('RS', None)], f"({acc})")
    check("raw解析 analyze_raw_ws互換",
          splan.analyze_raw_ws(bytes([0xB0, 5, 0x43, 0xB1, 3, 1, 0x42]))
          == [3])

    # 復元対象 R: 書く/読む/未知RS/既知RS(G) は入り、
    # 無関係グリフと既知 RS(shadow) は入らない。RS 範囲内は許可。
    p = plan(top_tapes=[('t', 2)], glyphs=[
        glyph([('assign', 'g', ('lit', 2))]),
        glyph([('decl', 'x', ('var', 'g'))]),
        glyph([UNKNOWN_RS]),
        glyph([rs(1)]),          # g を読む
        glyph(),
        glyph([rs(2)]),          # shadow スロットを読む (範囲内許可)
    ])
    check("RS 復元対象Rの限定",
          p.shadow_identities == [0] and p.restore_glyphs == [0, 1, 2, 3],
          f"(R={p.restore_glyphs})")
    # 未知 RS[] は S を拡大しない
    p = plan(glyphs=[glyph([UNKNOWN_RS])])
    check("RS 未知はS拡大なし・R入り",
          p.shadow_size == 0 and p.restore_glyphs == [0])

    # 既知 RS[] は直接API最終座標では範囲内なら予約・既存含め許可、
    # 範囲外のみ TH116（仕様5.5.1。ソース経路は別判定）
    expect_error("RS 範囲外はTH116", "TH116",
                 lambda: plan(glyphs=[glyph([rs(200)])]))
    check("RS 予約0は範囲内許可",
          plan(glyphs=[glyph([rs(0)])]).shadow_size == 0)
    check("RS 既存スロットは範囲内許可",
          plan(base_storage=153,
               glyphs=[glyph([rs(5)])]).shadow_size == 0)
    expect_error("RS 負スロットはTH116", "TH116",
                 lambda: plan(glyphs=[glyph(
                     [('raw', bytes([0xB8, 0xFF, 0xFF, 0x43]))])]))

    # WS[] 禁止分類
    expect_error("WS 予約0はTH116", "TH116",
                 lambda: plan(glyphs=[glyph([ws(0)])]))
    expect_error("WS 既存スロットはTH116", "TH116",
                 lambda: plan(base_storage=153, glyphs=[glyph([ws(5)])]))
    expect_error("WS stabホストはTH116", "TH116",
                 lambda: plan(base_storage=153, stab_reserve=1,
                              glyphs=[glyph([ws(153)])]),
                 contains="stab")
    expect_error("WS 範囲外はTH116", "TH116",
                 lambda: plan(glyphs=[glyph([ws(200)])]))
    # scratch: グリフ scratch (ローカル x の次) / shift 一時 / stab 領域
    fns = {'f': {'params': ['a', 'b'], 'body': [('return', ('var', 'a'))]}}
    expect_error("WS グリフscratchはTH116", "TH116",
                 lambda: plan(prep_stmts=[], top_tapes=[],
                              glyphs=[glyph([
                                  ('decl', 'x', ('call', 'f',
                                                 [('lit', 1), ('lit', 2)])),
                                  ws(2)])],
                              functions=fns),
                 contains="scratch")
    # RS は範囲内なら scratch でも許可
    p = plan(prep_stmts=[], top_tapes=[],
             glyphs=[glyph([('decl', 'x', ('call', 'f',
                                            [('lit', 1), ('lit', 2)])),
                            rs(2)])],
             functions=fns)
    check("RS scratch範囲内は許可", p.total_storage > 2)
    expect_error("WS shift一時scratchはTH116", "TH116",
                 lambda: plan(prep_stmts=[], top_tapes=[],
                              glyphs=[glyph([ws(1)], needs_shift=True)]),
                 contains="scratch")
    expect_error("WS stab領域scratchはTH116", "TH116",
                 lambda: plan(prep_stmts=[], top_tapes=[],
                              glyphs=[glyph([ws(1)],
                                            stab={'stepping': 'Discrete'},
                                            npts=4)]),
                 contains="scratch")
    # 他フレーム / 自フレーム許可
    fns2 = {
        'f': {'params': ['a'], 'body': [
            ('decl', 'y', ('call', 'g', [('var', 'a')])), ws(4),
            ('return', ('var', 'y'))]},
        'g': {'params': ['b'], 'body': [('return', ('var', 'b'))]},
    }
    expect_error("WS 他フレームはTH116", "TH116",
                 lambda: plan(prep_stmts=[], top_tapes=[],
                              glyphs=[glyph([('decl', 'x',
                                              ('call', 'f', [('lit', 1)]))])],
                              functions=fns2),
                 contains="他フレーム")
    fns3 = {
        'f': {'params': ['a'], 'body': [
            ('decl', 'y', ('call', 'g', [('var', 'a')])), ws(2),
            ('return', ('var', 'y'))]},
        'g': {'params': ['b'], 'body': [('return', ('var', 'b'))]},
    }
    p = plan(prep_stmts=[], top_tapes=[],
             glyphs=[glyph([('decl', 'x', ('call', 'f', [('lit', 1)]))])],
             functions=fns3)
    check("WS 自フレームは許可", p.frame_size == 3)
    # 文脈非所有: prep からグリフ共有エフェメラル
    expect_error("WS 文脈非所有はTH116", "TH116",
                 lambda: plan(top_tapes=[],
                              prep_stmts=[('decl', 'g', ('lit', 1)),
                                          ws(2)],
                              glyphs=[glyph([('decl', 'x', ('lit', 0))])]),
                 contains="文脈非所有")


# --- 生成: 保存 prep 末・復元 R 限定 -------------------------------------------

def test_generation(tmp):
    prog = gen.Program(
        glyphs=[
            gen.GlyphProgram(0x48, ops=list(ALIGN_OPS), scalar_stmts=[
                ('assign', 'g', ('lit', 43)),
                ('twrite', 't', ('lit', 2), ('lit', 7)),
                ('decl', 'x', ('var', 'g'))]),
            gen.GlyphProgram(0x41, ops=[("align", ("edge", "Baseline"))],
                             ignore_dof=True),
        ],
        prep_stmts=[('decl', 'g', ('lit', 42))],
        top_tapes=[('t', 4)])
    out = tmp / "shadow-out.ttf"
    generated = gen.modify_generated(
        DEJAVU, out, mp.ModifyConfig(mode="keep-append"), prog)
    p = generated.storage_plan
    check("生成 asm無し大域+tape書込みがshadow対象",
          not p.has_asm and p.shadow_identities == [0, 3]
          and p.restore_glyphs == [0],
          f"(S={p.shadow_identities} targets={p.shadow_targets})")
    check("生成 保存列はprep末",
          generated.payload.prep.endswith(gen._shadow_save_code(p)))
    restore = gen._shadow_restore_code(p)
    h_instr = generated.payload.glyph_instr[generated.glyph_gids[0x48]]
    a_instr = generated.payload.glyph_instr[generated.glyph_gids[0x41]]
    check("生成 復元列はRグリフ先頭のみ",
          h_instr.startswith(restore) and not a_instr.startswith(restore)
          and restore not in a_instr)
    # Keep+Append 実ファイルでは既存命令 -> GS初期化 -> 復元列の順
    from fontTools.ttLib import TTFont
    fout = TTFont(out)
    h_bc = fout["glyf"]["H"].program.getBytecode()
    check("生成 GS初期化直後に復元列",
          mp.GS_INIT + restore in h_bc)
    vtlib.FTRUN = str(Path(__file__).parent.parent / "kit" / "patched"
                      / "ftrun")
    r, _ = vtlib.run(str(out), ppem=32, interp=35,
                     flags=vtlib.NOAUTO | 0x80,
                     gids=(generated.glyph_gids[0x48],))
    check("生成 FreeType受理", r[0]["err"] == 0, f"(err={r[0]['err']})")

    # prep のみ到達関数の書込みでは shadow を確保しない
    prog2 = gen.Program(
        glyphs=[gen.GlyphProgram(0x48, ops=list(ALIGN_OPS),
                                 scalar_stmts=[
                                     ('decl', 'x', ('var', 'g'))])],
        functions={'f': {'params': [], 'body': [
            ('assign', 'g', ('lit', 5)), ('return', ('lit', 1))]}},
        prep_stmts=[('decl', 'g', ('call', 'f', []))])
    font = mp.open_input(DEJAVU)
    g2 = gen.generate_payload(font, mp.ModifyConfig(), prog2)
    check("生成 prepのみ到達はshadow無し",
          g2.storage_plan.shadow_size == 0
          and g2.storage_plan.restore_glyphs == [0])


# --- ソース経路 -----------------------------------------------------------------

def test_source(tmp):
    def src_with_asm(asm):
        return ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
                'Baseline.AlignToGrid(); unsafe(AllowStackGlitch) '
                f'{{ asm {{ {asm} }} }} }}')

    cases = [
        ("ソース WS slot0はTH116", "PUSHB[1] 0, 1; WS[];", "TH116"),
        ("ソース RS slot0はTH116", "PUSHB[0] 0; RS[]; POP[];", "TH116"),
        ("ソース WS既存slotはTH116", "PUSHB[1] 5, 1; WS[];", "TH116"),
        ("ソース RS既存slotはTH116", "PUSHB[0] 5; RS[]; POP[];", "TH116"),
        ("ソース WS計算slot0はTH116",
         "PUSHB[1] 1, 1; SUB[]; PUSHB[0] 1; WS[];", "TH116"),
        ("ソース BYTE WS slot0はTH116",
         "BYTE 0xB1, 0, 1, 0x42;", "TH116"),
        ("ソース CALLはTH073", "PUSHB[0] 0; CALL[];", "TH073"),
        # fullpath 検証の TH116 (Standalone 範囲外) は TH073 に潰さない
        ("ソース WS範囲外はfullpath TH116優先",
         "PUSHB[1] 200, 1; WS[];", "TH116"),
    ]
    for name, asm, code in cases:
        expect_error(name, code, lambda asm=asm: srcmod.modify_source(
            DEJAVU, tmp / "src-bad.ttf", mp.ModifyConfig(),
            src_with_asm(asm)))
    # Standalone 配置では大域スロットでも Modify では絶対参照 TH073
    # (Replace 配置では既存スロット範囲が無いため TH116 にならない。
    # Keep+Append では slot1 は既存範囲で TH116 になる)
    expect_error("ソース WS絶対参照はTH073", "TH073",
                 lambda: srcmod.modify_source(
                     DEJAVU, tmp / "src-bad.ttf",
                     mp.ModifyConfig(mode="replace"),
                     'prep { var g: int = 1; } '
                     + src_with_asm("PUSHB[1] 1, 1; WS[];")))


# --- FDEF / CVT / 命令長 ---------------------------------------------------------

def test_resource_codes():
    font = mp.open_input(DEJAVU)
    cfg = mp.ModifyConfig(mode="keep-append")
    base = mp.make_plan(font, cfg, mp.Payload())
    # FDEF: 自体超過 TH110 / オフセットのみ TH113 / ちょうど受理
    expect_error("FDEF 自体超過はTH110", "TH110",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(new_functions=65536)))
    expect_error("FDEF オフセットのみ超過はTH113", "TH113",
                 lambda: mp.make_plan(
                     font, cfg,
                     mp.Payload(new_functions=65535 - base.base_fdef + 1)))
    mp.make_plan(font, cfg,
                 mp.Payload(new_functions=65535 - base.base_fdef))
    check("FDEF 総量65535受理", True)
    # CVT: 自体超過 TH105 / オフセットのみ TH113 / ちょうど受理
    expect_error("CVT 自体超過はTH105", "TH105",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(cvt=[0] * 65536)))
    expect_error("CVT オフセットのみ超過はTH113", "TH113",
                 lambda: mp.make_plan(
                     font, cfg,
                     mp.Payload(cvt=[0] * (65535 - base.base_cvt + 1))))
    mp.make_plan(font, cfg, mp.Payload(cvt=[0] * (65535 - base.base_cvt)))
    check("CVT 総量65535受理", True)

    # 命令長 (グリフ): 既存+GS+追加ちょうど受理、+1 は TH113、
    # 追加自体 65536 は TH111
    gid = mp.resolve_glyph(font, unicode_cp=0x41)
    existing = len(font["glyf"]["A"].program.getBytecode())
    fit = 65535 - existing - len(mp.GS_INIT)
    mp.make_plan(font, cfg, mp.Payload(glyph_instr={gid: b"\x01" * fit}))
    check("命令長 グリフ総量65535受理", True, f"(existing={existing})")
    expect_error("命令長 グリフ既存+追加超過はTH113", "TH113",
                 lambda: mp.make_plan(
                     font, cfg,
                     mp.Payload(glyph_instr={gid: b"\x01" * (fit + 1)})))
    expect_error("命令長 グリフ追加自体超過はTH111", "TH111",
                 lambda: mp.make_plan(
                     font, cfg,
                     mp.Payload(glyph_instr={gid: b"\x01" * 65536})))
    # 追加部は GS 初期化列を含むため、Payload 自体が上限内でも
    # GS 込みで超えれば TH111
    expect_error("命令長 グリフGS込み追加超過はTH111", "TH111",
                 lambda: mp.make_plan(
                     font, cfg,
                     mp.Payload(glyph_instr={
                         gid: b"\x01" * (65536 - len(mp.GS_INIT))})))
    # Replace では既存を数えない
    rcfg = mp.ModifyConfig(mode="keep-append",
                           components={"glyph_instr": "replace"})
    mp.make_plan(font, rcfg, mp.Payload(glyph_instr={gid: b"\x01" * 65535}))
    check("命令長 Replace追加65535受理", True)
    expect_error("命令長 Replace追加超過はTH111", "TH111",
                 lambda: mp.make_plan(
                     font, rcfg,
                     mp.Payload(glyph_instr={gid: b"\x01" * 65536})))
    # prep / fpgm も同じ区別
    prep_existing = len(font["prep"].program.getBytecode())
    prep_fit = 65535 - prep_existing - len(mp.GS_INIT)
    mp.make_plan(font, cfg, mp.Payload(prep=b"\x01" * prep_fit))
    check("命令長 prep総量65535受理", True)
    expect_error("命令長 prep既存+追加超過はTH113", "TH113",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(prep=b"\x01" * (prep_fit + 1))))
    expect_error("命令長 prep追加自体超過はTH111", "TH111",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(prep=b"\x01" * 65536)))
    fpgm_existing = len(font["fpgm"].program.getBytecode())
    fpgm_fit = 65535 - fpgm_existing
    mp.make_plan(font, cfg, mp.Payload(fpgm=b"\x01" * fpgm_fit))
    check("命令長 fpgm総量65535受理", True)
    expect_error("命令長 fpgm既存+追加超過はTH113", "TH113",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(fpgm=b"\x01" * (fpgm_fit + 1))))
    expect_error("命令長 fpgm追加自体超過はTH111", "TH111",
                 lambda: mp.make_plan(font, cfg,
                                      mp.Payload(fpgm=b"\x01" * 65536)))


# --- stab 会計 -------------------------------------------------------------------

def test_stab_alloc():
    # 期待値変更 (K06 round2 統合): 旧 Continuous max(20,16+4P) は
    # フィールドテープ実使用分だったが、並行RNG生成へ置換して
    # テープを廃止したため一律20が正 (仕様5.6.2節8項改訂)。
    check("stab確保量 式",
          splan.stab_alloc('Discrete', 10) == 20
          and splan.stab_alloc('Continuous', 0) == 20
          and splan.stab_alloc('Continuous', 1) == 20
          and splan.stab_alloc('Continuous', 2) == 20
          and splan.stab_alloc('Continuous', 10) == 20)
    for stepping, npts, want in (('Discrete', 10, 20),
                                 ('Continuous', 1, 20),
                                 ('Continuous', 10, 20)):
        p = plan(prep_stmts=[], top_tapes=[],
                 glyphs=[glyph(stab={'stepping': stepping}, npts=npts)])
        check(f"stab確保量 計画 {stepping} P={npts}",
              p.stab_allocs[0] == want, f"({p.stab_allocs})")
    # 生成実使用 <= 確保量 (不足確保では生成段が止める)
    font = mp.open_input(DEJAVU)
    for stepping, want in (('Discrete', 20), ('Continuous', 20)):
        prog = gen.Program(
            glyphs=[gen.GlyphProgram(
                0x48, ops=list(ALIGN_OPS),
                stab={'interval': 10, 'select': 'All',
                      'stepping': stepping, 'default': 32,
                      'exceptions': [], 'inject': False})],
            uses_stab=True)
        g = gen.generate_payload(
            font, mp.ModifyConfig(stab_host_time="relocate"), prog)
        check(f"stab生成 {stepping} 確保量と実使用照合",
              g.storage_plan.stab_allocs[0] == want,
              f"({g.storage_plan.stab_allocs})")
    # Continuous All の実使用は13スロット (変数13、spillなし)。
    # 確保20で生成可、実使用未満の確保12では照合で止まる。
    # (旧テストの確保48/47境界はフィールドテープ4P前提で陳腐化)
    gp = gen.GlyphProgram(
        0x48, ops=list(ALIGN_OPS),
        stab={'interval': 10, 'select': 'All', 'stepping': 'Continuous',
              'default': 32, 'exceptions': [], 'inject': False})
    prog = gen.Program(glyphs=[gp], uses_stab=True)
    helpers = gen._program_helpers(prog)
    fid_map = {n: 100 + i for i, n in enumerate(helpers)}
    code, _warn = gen._stab_code(gp, 43, 8, 153, 200, 20, fid_map)
    check("stab生成 Continuous確保20で生成可", len(code) > 0)
    expect_error("stab生成 Continuous確保12は不足", "TH073",
                 lambda: gen._stab_code(gp, 43, 8, 153, 200, 12, fid_map))


def main():
    test_identity()
    test_fixed_point()
    test_raw_rs_and_prohibitions()
    test_resource_codes()
    test_stab_alloc()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for fn in (test_generation, test_source):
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
