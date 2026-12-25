#!/usr/bin/env python3
"""compiler127 系統A: Modify表合成の fullpath 単一入口統合。

従来 UNINTEGRATED 第3件は「Modify表合成コードが modify/ にあり
fullpath に統合されていない。compile_entry(profile='modify') は
ソース経路へ遅延委譲するが、直接 generate.Program API は入口を
迂回し、プロファイルで結果型が異なる」という残件だった。

本弾で入口を完成させる:
- compile_entry(profile='modify') が合成入力3種すべてを受ける:
  src テキスト / program= 直接 generate.Program /
  payload= 直接 modify_proto.Payload。
- program/payload はファイル経路 (input_path+output_path) と
  メモリ内経路 (font=TTFont) の両方を受ける。
- いずれも modify/ の既存経路への委譲そのもので、直接呼出と
  出力バイト・payload・plan・warnings が同一 (正常入力バイト
  不変)。合成コード自体は modify/ モジュールに残るが、それは
  モジュール構造であって未統合の経路ではない。
- compile_entry_unified は program/payload 経路でも EntryResult
  へ統一する (raw は Generated / Plan)。
- 引数規律: 合成入力はちょうど1つ、経路はちょうど1つ。
  混在・欠落は黙って無視せず ValueError。
- 診断は既存 TH コードのまま伝播し、出力ファイルは作らない。

失敗は FAIL 明示・非0終了。GA/凍結/完了宣言はしない。
"""
from __future__ import annotations

import copy
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]
ALIGN_H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); }')


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def program():
    return gen.Program(
        glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))], cvt=[200])


def payload_key(p):
    return (p.fpgm, p.prep, tuple(p.cvt),
            tuple(sorted(p.glyph_instr.items())), p.gasp,
            p.new_functions, p.new_storage, p.uses_stab,
            p.max_stack, p.max_twilight,
            tuple(sorted(p.metrics.items())), tuple(p.kerning))


def plan_key(pl):
    return (pl.upem, pl.base_fdef, pl.base_cvt, pl.base_storage,
            pl.stab_slot, tuple(sorted(pl.modes.items())))


def expect_value_error(name, fn):
    try:
        fn()
    except ValueError:
        check(name, True)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(ValueErrorにならなかった)")


def expect_th(name, code, fn, absent=None):
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == code
              and (absent is None or not Path(absent).exists()),
              f"({e.code})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        inp = tmp / "in.ttf"
        shutil.copy(DEJAVU, inp)

        # --- program ファイル経路: 入口 == modify_generated 直接 ---
        out_e, out_d = tmp / "prog-entry.ttf", tmp / "prog-direct.ttf"
        g_e = fullpath.compile_entry(profile="modify", program=program(),
                                     input_path=inp, output_path=out_e)
        g_d = gen.modify_generated(inp, out_d, mp.ModifyConfig(),
                                   program())
        check("program入口 出力バイト=直接",
              out_e.read_bytes() == out_d.read_bytes(),
              f"(len={out_e.stat().st_size} sha256="
              f"{hashlib.sha256(out_e.read_bytes()).hexdigest()[:16]})")
        check("program入口 payload/plan/warnings=直接",
              payload_key(g_e.payload) == payload_key(g_d.payload)
              and plan_key(g_e.plan) == plan_key(g_d.plan)
              and g_e.warnings == g_d.warnings
              and g_e.glyph_gids == g_d.glyph_gids
              and g_e.target_gids == g_d.target_gids)
        # dict config は ModifyConfig と同一
        out_c = tmp / "prog-dictcfg.ttf"
        fullpath.compile_entry(
            profile="modify", program=program(), input_path=inp,
            output_path=out_c,
            config={"components": {"glyph_instr": "replace"}})
        out_c2 = tmp / "prog-objcfg.ttf"
        gen.modify_generated(
            inp, out_c2,
            mp.ModifyConfig(components={"glyph_instr": "replace"}),
            program())
        check("program入口 dict config=ModifyConfig",
              out_c.read_bytes() == out_c2.read_bytes())
        # ヘルパ直接 == 入口
        out_h = tmp / "prog-helper.ttf"
        fullpath.compile_modify_program(program(), inp, out_h)
        check("compile_modify_program=入口",
              out_h.read_bytes() == out_e.read_bytes())

        # --- program メモリ内経路: 入口 == generate_payload 直接 ---
        g_fe = fullpath.compile_entry(profile="modify",
                                      program=program(),
                                      font=mp.open_input(DEJAVU))
        g_fd = gen.generate_payload(mp.open_input(DEJAVU),
                                    mp.ModifyConfig(), program())
        check("program font経路 payload/plan=直接",
              payload_key(g_fe.payload) == payload_key(g_fd.payload)
              and plan_key(g_fe.plan) == plan_key(g_fd.plan)
              and g_fe.warnings == g_fd.warnings)

        # --- payload ファイル経路: 入口 == modify_file 直接 ---
        base_payload = g_d.payload
        out_pe, out_pd = tmp / "pay-entry.ttf", tmp / "pay-direct.ttf"
        pl_e = fullpath.compile_entry(
            profile="modify", payload=copy.deepcopy(base_payload),
            input_path=inp, output_path=out_pe)
        pl_d = mp.modify_file(inp, out_pd, mp.ModifyConfig(),
                              copy.deepcopy(base_payload))
        check("payload入口 出力バイト=直接",
              out_pe.read_bytes() == out_pd.read_bytes(),
              f"(len={out_pe.stat().st_size})")
        check("payload入口 plan=直接",
              isinstance(pl_e, mp.Plan)
              and plan_key(pl_e) == plan_key(pl_d))
        check("payload経路出力=program経路出力",
              out_pe.read_bytes() == out_d.read_bytes())
        # 空 payload / dict config
        out_empty = tmp / "pay-empty.ttf"
        fullpath.compile_entry(profile="modify", payload=mp.Payload(),
                               input_path=inp, output_path=out_empty,
                               config={})
        out_empty2 = tmp / "pay-empty2.ttf"
        mp.modify_file(inp, out_empty2, mp.ModifyConfig(), mp.Payload())
        check("payload空 入口=直接",
              out_empty.read_bytes() == out_empty2.read_bytes())
        out_ph = tmp / "pay-helper.ttf"
        fullpath.compile_modify_payload(copy.deepcopy(base_payload),
                                        inp, out_ph)
        check("compile_modify_payload=入口",
              out_ph.read_bytes() == out_pe.read_bytes())

        # --- payload メモリ内経路: 入口 == make_plan+apply_modify ---
        font_e, font_d = mp.open_input(DEJAVU), mp.open_input(DEJAVU)
        pl_fe = fullpath.compile_entry(
            profile="modify", payload=copy.deepcopy(base_payload),
            font=font_e)
        cfg = mp.ModifyConfig()
        pl_fd = mp.make_plan(font_d, cfg, copy.deepcopy(base_payload))
        mp.apply_modify(font_d, cfg, copy.deepcopy(base_payload), pl_fd)
        tags = ("head", "maxp", "hhea", "hmtx", "glyf", "fpgm",
                "prep", "cvt ", "gasp")
        check("payload font経路 plan/テーブル=直接",
              plan_key(pl_fe) == plan_key(pl_fd)
              and all(font_e.getTableData(t) == font_d.getTableData(t)
                      for t in tags if t in font_e and t in font_d))

        # --- ソース経路 (既存) も同じ入口で不変 ---
        out_s, out_s2 = tmp / "src-entry.ttf", tmp / "src-direct.ttf"
        fullpath.compile_entry(ALIGN_H, profile="modify",
                               input_path=inp, output_path=out_s)
        srcmod.modify_source(inp, out_s2, mp.ModifyConfig(), ALIGN_H)
        check("src入口 出力バイト=直接 (従来どおり)",
              out_s.read_bytes() == out_s2.read_bytes())

        # --- unified: program/payload でも EntryResult ---
        out_u = tmp / "uni-prog.ttf"
        m = fullpath.compile_entry_unified(
            profile="modify", program=program(), input_path=inp,
            output_path=out_u)
        check("unified program EntryResult",
              m.profile == "modify" and m.ok and m.codes == []
              and m.output_path == out_u
              and isinstance(m.raw, gen.Generated)
              and m.warnings == list(m.raw.warnings)
              and out_u.read_bytes() == out_e.read_bytes())
        out_up = tmp / "uni-pay.ttf"
        m2 = fullpath.compile_entry_unified(
            profile="modify", payload=copy.deepcopy(base_payload),
            input_path=inp, output_path=out_up)
        check("unified payload EntryResult (warnings空・raw=Plan)",
              m2.ok and m2.warnings == [] and m2.output_path == out_up
              and isinstance(m2.raw, mp.Plan)
              and out_up.read_bytes() == out_pe.read_bytes())
        m3 = fullpath.compile_entry_unified(
            profile="modify", program=program(),
            font=mp.open_input(DEJAVU))
        check("unified program font経路 output_path=None",
              m3.ok and m3.output_path is None
              and payload_key(m3.raw.payload)
              == payload_key(g_fd.payload))

        # --- 診断伝播: 既存 TH コード・出力なし ---
        bad1 = tmp / "bad-prog.ttf"
        expect_th("program不正op TH073・出力なし", "TH073",
                  lambda: fullpath.compile_entry(
                      profile="modify",
                      program=gen.Program(glyphs=[gen.GlyphProgram(
                          0x48, ops=[("bogus",)])]),
                      input_path=inp, output_path=bad1),
                  absent=bad1)
        bad2 = tmp / "bad-pay.ttf"
        expect_th("payload範囲外gid TH071・出力なし", "TH071",
                  lambda: fullpath.compile_entry(
                      profile="modify",
                      payload=mp.Payload(glyph_instr={999999: b"\x00"}),
                      input_path=inp, output_path=bad2),
                  absent=bad2)
        expect_th("unified program診断も TH 例外", "TH073",
                  lambda: fullpath.compile_entry_unified(
                      profile="modify",
                      program=gen.Program(glyphs=[gen.GlyphProgram(
                          0x48, ops=[("bogus",)])]),
                      font=mp.open_input(DEJAVU)))

        # --- 引数規律 ---
        font = mp.open_input(DEJAVU)
        for name, fn in [
                ("standalone program指定",
                 lambda: fullpath.compile_entry("x", program=program())),
                ("standalone payload指定",
                 lambda: fullpath.compile_entry(
                     "x", payload=mp.Payload())),
                ("standalone font指定",
                 lambda: fullpath.compile_entry("x", font=font)),
                ("standalone src欠落",
                 lambda: fullpath.compile_entry()),
                ("modify 入力なし",
                 lambda: fullpath.compile_entry(
                     profile="modify", input_path=inp,
                     output_path=tmp / "x.ttf")),
                ("modify src+program併記",
                 lambda: fullpath.compile_entry(
                     ALIGN_H, profile="modify", program=program(),
                     input_path=inp, output_path=tmp / "x.ttf")),
                ("modify program+payload併記",
                 lambda: fullpath.compile_entry(
                     profile="modify", program=program(),
                     payload=mp.Payload(), input_path=inp,
                     output_path=tmp / "x.ttf")),
                ("modify src+font",
                 lambda: fullpath.compile_entry(
                     ALIGN_H, profile="modify", font=font)),
                ("modify program font+path併記",
                 lambda: fullpath.compile_entry(
                     profile="modify", program=program(), font=font,
                     input_path=inp, output_path=tmp / "x.ttf")),
                ("modify payload 経路なし",
                 lambda: fullpath.compile_entry(
                     profile="modify", payload=mp.Payload())),
                ("modify program contours指定",
                 lambda: fullpath.compile_entry(
                     profile="modify", program=program(), contours={},
                     input_path=inp, output_path=tmp / "x.ttf")),
                ("unknown profile + program",
                 lambda: fullpath.compile_entry(
                     profile="bogus", program=program())),
                ("unified modify 入力なし",
                 lambda: fullpath.compile_entry_unified(
                     profile="modify", input_path=inp,
                     output_path=tmp / "x.ttf"))]:
            expect_value_error(f"引数規律 {name}", fn)

    # --- fresh process: standalone は modify/ を読まず、
    #     program 経路で初めて遅延到達する ---
    kit = Path(__file__).parent.parent / "kit" / "patched"
    modify_dir = Path(__file__).parent
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "fresh.ttf"
        code = (
            "import sys; sys.path.insert(0, %r)\n"
            "import fullpath\n"
            "r = fullpath.compile_entry(%r)\n"
            "assert r.ok and '_ts_modify_source' not in sys.modules\n"
            "sys.path.insert(0, %r)\n"
            "import generate as gen\n"
            "prog = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops="
            "[('align', ('stem', 'Leftmost')),"
            " ('align', ('edge', 'Baseline'))])], cvt=[200])\n"
            "g = fullpath.compile_entry(profile='modify',"
            " program=prog, input_path=%r, output_path=%r)\n"
            "assert g.payload.glyph_instr"
            " and '_ts_modify_source' in sys.modules\n"
            "print('fresh-ok')\n"
            % (str(kit),
               'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
               'HorizontalBar.Middle.AlignToGrid(); }',
               str(modify_dir), DEJAVU, str(out)))
        proc = subprocess.run([sys.executable, "-c", code],
                              capture_output=True, text=True)
        check("fresh process 遅延到達 (program経路)",
              proc.returncode == 0 and "fresh-ok" in proc.stdout
              and out.exists(),
              f"(rc={proc.returncode} err={proc.stderr.strip()[-200:]})")

    # --- UNINTEGRATED 第3件は解消済み ---
    check("UNINTEGRATED に Modify表合成項目なし",
          not any("Modify Profile table synthesis" in u
                  or "not merged" in u
                  for u in fullpath.UNINTEGRATED),
          f"(残り{len(fullpath.UNINTEGRATED)}件)")
    for u in fullpath.UNINTEGRATED:
        print(f"FAIL: UNINTEGRATED: {u}")

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
