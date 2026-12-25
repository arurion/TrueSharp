#!/usr/bin/env python3
"""round8: fullpath single entry -> Modify table synthesis.

compile_entry(profile='modify') must reach the existing Modify
synthesis (modify/source.modify_source) and produce byte-identical
output; compile_entry() default must stay identical to
compile_source.  Synthesis code stays in modify/ modules; since
compiler127 the direct generate.Program / modify_proto.Payload
APIs also go through the entry (test_compiler127_residual_a.py),
closing the former UNINTEGRATED 3rd item.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ALIGN_H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
           'Baseline.AlignToGrid(); }')


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def payload_key(g):
    p = g.payload
    return (p.fpgm, p.prep, tuple(p.cvt),
            tuple(sorted(p.glyph_instr.items())), p.gasp,
            p.new_functions, p.new_storage, p.uses_stab,
            p.max_stack, p.max_twilight,
            tuple(sorted(p.metrics.items())), tuple(p.kerning))


def plan_key(g):
    pl = g.plan
    return (pl.upem, pl.base_fdef, pl.base_cvt, pl.base_storage,
            pl.stab_slot, tuple(sorted(pl.modes.items())))


def compare_modify(name, tmp, text, entry_config, direct_config):
    src = tmp / f"{name}-in.ttf"
    shutil.copy(DEJAVU, src)
    out_entry, out_direct = tmp / f"{name}-entry.ttf", tmp / f"{name}-direct.ttf"
    g_entry = fullpath.compile_entry(
        text, profile="modify", input_path=src,
        output_path=out_entry, config=entry_config)
    g_direct = srcmod.modify_source(src, out_direct, direct_config, text)
    b_entry, b_direct = out_entry.read_bytes(), out_direct.read_bytes()
    check(f"{name} 出力バイト一致", b_entry == b_direct,
          f"(len={len(b_entry)} sha256={hashlib.sha256(b_entry).hexdigest()[:16]})")
    check(f"{name} payload一致", payload_key(g_entry) == payload_key(g_direct))
    check(f"{name} plan一致", plan_key(g_entry) == plan_key(g_direct),
          f"(plan={plan_key(g_entry)})")
    check(f"{name} warnings/helpers/peak一致",
          g_entry.warnings == g_direct.warnings
          and g_entry.helpers == g_direct.helpers
          and g_entry.static_stack_peak == g_direct.static_stack_peak
          and g_entry.glyph_gids == g_direct.glyph_gids,
          f"(warn={g_entry.warnings})")
    return g_entry


def main():
    # --- standalone: entry default == compile_source ---
    text = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
            'HorizontalBar.Middle.AlignToGrid(); }')
    r_entry = fullpath.compile_entry(text)
    r_direct = fullpath.compile_source(text)
    check("standalone entry==compile_source",
          r_entry.ok == r_direct.ok and r_entry.codes == r_direct.codes
          and r_entry.bytecode == r_direct.bytecode
          and r_entry.font_bytes == r_direct.font_bytes
          and r_entry.tables == r_direct.tables,
          f"(ok={r_entry.ok} font={len(r_entry.font_bytes)}B)")
    r_bad = fullpath.compile_entry('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }')
    check("standalone 診断も同一経路", r_bad.codes == ["TH002"], f"({r_bad.codes})")

    # --- argument discipline: mismatches are loud, never ignored ---
    for name, kw in [
            ("unknown profile", dict(profile="bogus")),
            ("modify 入出力欠落", dict(profile="modify")),
            ("modify contours指定", dict(profile="modify", input_path="a",
                                          output_path="b", contours={})),
            ("standalone input指定", dict(input_path="a")),
            ("standalone config指定", dict(config={}))]:
        try:
            fullpath.compile_entry(text, **kw)
        except ValueError:
            check(f"引数規律 {name}", True)
        else:
            check(f"引数規律 {name}", False, "(ValueErrorにならなかった)")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # tokens/fpgm/when: config=None (default) vs ModifyConfig()
        compare_modify(
            "tokens-when", tmp,
            'tokens { val W = 240.funits; } '
            'fpgm { fn dbl(p: int) -> int { return p + p; } } '
            'glyph("H") { VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); '
            'Baseline.AlignToGrid(); '
            'when (ppem) { in 8..20 => Baseline.ShiftY(0.5.px), '
            'in 30..40 => Baseline.ShiftY(1.px), } }',
            None, mp.ModifyConfig())
        # metrics/kerning tables through the entry
        compare_modify(
            "metrics-kern", tmp,
            'metrics("H") { advance = 1600.funits; lsb = 100.funits; } '
            'kerning { pair("H","A") => -300.funits; } ' + ALIGN_H,
            None, mp.ModifyConfig())
        # stab: dict config vs ModifyConfig object
        compare_modify(
            "stab-dictcfg", tmp,
            'unsafe(AllowCorruptor) glyph("H") { '
            'VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); '
            'stab { interval = 10.frames; select = All; '
            'stepping = Discrete; displacement { default = 0.5.px; } } }',
            {"stab_host_time": "relocate"},
            mp.ModifyConfig(stab_host_time="relocate"))
        # glyph_instr replace: ModifyConfig object passthrough
        # (full mode="replace" on hinted DejaVu is TH073 by design)
        compare_modify(
            "replace-objcfg", tmp, ALIGN_H,
            mp.ModifyConfig(components={"glyph_instr": "replace"}),
            mp.ModifyConfig(components={"glyph_instr": "replace"}))
        # compile_modify_source direct helper == entry
        src = tmp / "helper-in.ttf"
        shutil.copy(DEJAVU, src)
        out_h, out_e = tmp / "helper.ttf", tmp / "helper-entry.ttf"
        fullpath.compile_modify_source(ALIGN_H, src, out_h)
        fullpath.compile_entry(ALIGN_H, profile="modify", input_path=src,
                               output_path=out_e)
        check("compile_modify_source==entry",
              out_h.read_bytes() == out_e.read_bytes())
        # diagnostic propagation: TH019 recursion, no output file
        bad_out = tmp / "bad.ttf"
        try:
            fullpath.compile_entry(
                'fpgm { fn f(p: int) -> int { return f(p); } } ' + ALIGN_H,
                profile="modify", input_path=src, output_path=bad_out)
        except mp.ModifyError as e:
            check("modify 診断伝播 TH019", e.code == "TH019"
                  and not bad_out.exists(), f"({e.code})")
        else:
            check("modify 診断伝播 TH019", False, "(エラーにならなかった)")

    # fresh process: only fullpath imported; standalone must not
    # load modify/, modify profile must lazily reach synthesis
    import subprocess
    kit = Path(__file__).parent.parent / "kit" / "patched"
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "fresh.ttf"
        code = (
            "import sys; sys.path.insert(0, %r)\n"
            "import fullpath\n"
            "r = fullpath.compile_entry(%r)\n"
            "assert r.ok and '_ts_modify_source' not in sys.modules\n"
            "g = fullpath.compile_entry(%r, profile='modify',"
            " input_path=%r, output_path=%r)\n"
            "assert g.payload.glyph_instr and '_ts_modify_source'"
            " in sys.modules\n"
            "print('fresh-ok')\n"
            % (str(kit),
               'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
               'HorizontalBar.Middle.AlignToGrid(); }',
               ALIGN_H, DEJAVU, str(out)))
        proc = subprocess.run([sys.executable, "-c", code],
                              capture_output=True, text=True)
        check("fresh process 遅延到達",
              proc.returncode == 0 and "fresh-ok" in proc.stdout
              and out.exists(),
              f"(rc={proc.returncode} err={proc.stderr.strip()[-200:]})")

    # compiler127: Modify表合成の項目は解消済みで一覧に無い
    # (旧期待「3件維持・not merged」は是正対象そのもの)。
    check("UNINTEGRATED に Modify表合成項目なし",
          not any("Modify Profile table synthesis" in u
                  or "not merged" in u
                  for u in fullpath.UNINTEGRATED))
    for u in fullpath.UNINTEGRATED:
        print(f"FAIL: UNINTEGRATED: {u}")

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
