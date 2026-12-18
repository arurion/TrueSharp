#!/usr/bin/env python3
"""K06 round9 Modify: existing-part residual composition.

Keep+Append runs the added part on the stack depth the
existing part leaves (with the GS_INIT push in between), but
the peak accounting only max-merged the existing declared
maxStackElements with the added-part peak.  Now a
warning-free CFG analysis of the existing part certifies its
exit residual and the composed peak
residual + max(1, added_chunk_peak) is checked against the
declared limit (TH073) and carried into maxStackElements.

An existing part whose exit depth cannot be certified
(unknown CALL/LOOPCALL signature etc.) is NOT composed:
under unknown-call modelling DejaVuSans prep exit depth
measures 1040, and composing that would inflate
maxStackElements / invent TH073 on real fonts.  That case
keeps the old max-merge and remains a documented residual
FAIL.  The existing peak itself stays on the existing
maxStackElements side of the max-merge.

失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OPS = [("align", ("stem", "Leftmost")),
       ("align", ("edge", "Baseline"))]


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def leak_code(n):
    return bytes([0x40, n] + [1] * n)


def make_font(tmp, name, code):
    src = tmp / f"{name}.ttf"
    shutil.copy(DEJAVU, src)
    font = TTFont(src)
    prog = ttProgram.Program()
    prog.fromBytecode(code)
    font["glyf"]["H"].program = prog
    font.save(src)
    font.close()
    return src


def fn_prog():
    # added glyph chunk peak 67 (>> fn body, round8)
    return gen.Program(
        functions={"f": {"params": ["a"], "body": [
            ("return", ("bin", ">>", ("var", "a"), ("lit", 3)))]}},
        glyphs=[gen.GlyphProgram(
            0x48, ops=list(OPS),
            scalar_stmts=[("decl", "y",
                           ("call", "f", [("lit", 1000000)]))])])


def test_residual_unit():
    check("既存リーク100は (peak100, 残余100) と確定",
          mp.existing_exit_residual(leak_code(100)) == (100, 100))
    check("均衡既存部は残余0",
          mp.existing_exit_residual(bytes([0xB0, 1, 0x21]))
          == (1, 0))
    check("未知CALL既存部は確定不能 (None)",
          mp.existing_exit_residual(
              bytes([0xB0, 7, 0x2B, 0x21])) is None)
    check("空既存部は (0,0)",
          mp.existing_exit_residual(b"") == (0, 0))


def test_compose(tmp):
    src = make_font(tmp, "leak100", leak_code(100))
    g = gen.modify_generated(src, tmp / "leak100-out.ttf",
                             mp.ModifyConfig(), fn_prog())
    check("既存残余100+追加peak67=167に合成",
          g.static_stack_peak == 167
          and g.payload.max_stack == 167,
          f"({g.static_stack_peak})")
    src = make_font(tmp, "leak190", leak_code(190))
    try:
        gen.modify_generated(src, tmp / "leak190-out.ttf",
                             mp.ModifyConfig(), fn_prog())
        check("既存残余190+追加67=257はTH073", False,
              "(エラーなし)")
    except mp.ModifyError as e:
        check("既存残余190+追加67=257はTH073",
              e.code == "TH073", f"({e.code}: {e})")
    src = make_font(tmp, "balanced", bytes([0xB0, 1, 0x21]))
    g = gen.modify_generated(src, tmp / "balanced-out.ttf",
                             mp.ModifyConfig(), fn_prog())
    check("均衡既存部では追加peak67のまま",
          g.static_stack_peak == 67,
          f"({g.static_stack_peak})")
    # Unknown CALL signature: not composed (documented
    # residual FAIL), no invented inflation.
    src = make_font(tmp, "unknowncall",
                    bytes([0xB0, 7, 0x2B, 0x21]))
    g = gen.modify_generated(src, tmp / "unknown-out.ttf",
                             mp.ModifyConfig(), fn_prog())
    check("未知CALL既存部は合成せず67 (残FAIL明記)",
          g.static_stack_peak == 67,
          f"({g.static_stack_peak})")


def test_direct_payload(tmp):
    src = make_font(tmp, "direct", leak_code(100))
    font = TTFont(src)
    gid = font.getGlyphID("H")
    font["maxp"].maxStackElements = 32
    payload = mp.Payload(
        glyph_instr={gid: bytes([0xB0, 1, 0x21])}, max_stack=10)
    plan = mp.make_plan(font, mp.ModifyConfig(), payload)
    mp.apply_modify(font, mp.ModifyConfig(), payload, plan)
    check("直接Payloadも残余100+申告10=110をmaxpへ",
          font["maxp"].maxStackElements == 110,
          f"({font['maxp'].maxStackElements})")
    font.close()


def main():
    test_residual_unit()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        test_compose(tmp)
        test_direct_payload(tmp)
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS (K06 round9 Modify)")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
