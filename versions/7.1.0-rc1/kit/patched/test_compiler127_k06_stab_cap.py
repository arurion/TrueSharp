#!/usr/bin/env python3
"""compiler127 system C: stab select=All / K06 total-instruction
cap closed as a documented limitation (not UNINTEGRATED).

Closure shape (Gemini direction 2026-12-25, beta2 criterion):
TH238 stays a warning; no completion guarantee is claimed.
What this test fixes:

- Over-cap select=All still generates output with exactly one
  TH238 warning per glyph (Standalone source, Modify source,
  Modify direct Program API) -- not fatal, not silent.
- Under-cap and RandomSinglePoint do not warn.
- A second stab block in one glyph is TH046 fatal, so stab
  fragments cannot silently aggregate past the cap.
- Documented non-coverage is explicit, not accidental: stab
  under cap plus a heavy compute loop produces no TH238,
  because the estimate is fragment-only and aggregate totals
  are out of guarantee (spec 5.6.2(3) / 7.2(2)).  This case
  records the limitation; it is not a completion claim.
- Huge P still warns and generates (no compile-time
  truncation of the fragment; TH111 bounds total code).
- Spec / diag hint / README / release-notes carry the
  out-of-guarantee wording, and UNINTEGRATED no longer lists
  the stab cap item.

Exit 0 iff all pass.  No GA/freeze/completion declaration.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

_BASE = os.path.dirname(os.path.abspath(__file__))
_ROOT = Path(_BASE).parent.parent
sys.path.insert(0, _BASE)
sys.path.insert(0, str(_ROOT / "modify"))
sys.path.insert(0, str(_ROOT))
os.chdir(_BASE)

from fullpath import (compile_source, stab_all_estimate,  # noqa: E402
                      STAB_ALL_INS_CAP, UNINTEGRATED)
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
import diag_catalog  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from stage2_cases import build_outline_font  # noqa: E402

PASS = FAIL = 0


def case(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"PASS {name} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "HorizontalBar.Middle.AlignToGrid();")
STAB = ("stab { interval = 10.frames; stepping = Discrete; "
        "select = All; displacement { default = 0.5.px; } }")


def subdiv(p):
    pts, per = [], p // 4
    for i in range(per):
        pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per):
        pts.append((500, 700 * i // per, 1))
    for i in range(per):
        pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per):
        pts.append((100, 700 - 700 * i // per, 1))
    return [pts]


def src(body):
    return f'unsafe(AllowCorruptor) glyph("A") {{ {ALIGN} {body} }}'


# --- estimate boundary (shared coefficients, both profiles) ---
case("est-boundary",
     stab_all_estimate(184, "Discrete", 10, 32) <= STAB_ALL_INS_CAP
     < stab_all_estimate(188, "Discrete", 10, 32)
     and gen.stab_all_estimate(188, "Discrete", 10, 32)
     == stab_all_estimate(188, "Discrete", 10, 32))

# --- Standalone: over cap warns once, still generates ---
r = compile_source(src(STAB), {"A": subdiv(192)})
case("standalone-over-cap",
     r.ok and r.codes == ["TH238"] and len(r.font_bytes) > 0
     and r.diagnostics[0].phase == "warning",
     f"codes={r.codes} ok={r.ok} font={len(r.font_bytes)}")
r = compile_source(src(STAB), {"A": subdiv(184)})
case("standalone-under-cap", r.ok and r.codes == [],
     f"codes={r.codes}")
r = compile_source(
    src(STAB.replace("select = All", "select = RandomSinglePoint")),
    {"A": subdiv(400)})
case("standalone-rsp-no-warn", r.ok and r.codes == [],
     f"codes={r.codes}")

# --- duplicate stab cannot aggregate silently ---
r = compile_source(src(STAB + STAB), {"A": subdiv(120)})
case("duplicate-stab-th046",
     not r.ok and r.codes == ["TH046"] and not r.font_bytes,
     f"codes={r.codes} ok={r.ok}")

# --- documented non-coverage: aggregate total not estimated ---
heavy = (STAB + " compute { var i: int = 0; var s: int = 0; "
         "while (i < 200000) { s = s + i % 7; i = i + 1; } }")
r = compile_source(src(heavy), {"A": subdiv(120)})
case("limitation-aggregate-not-warned",
     r.ok and "TH238" not in r.codes,
     f"codes={r.codes} (fragment-only estimate; spec 7.2(2))")

# --- huge P: warns and generates (no compile-time truncation;
# align/IUP parts still grow with P and TH111 bounds the total) ---
r_big = compile_source(src(STAB), {"A": subdiv(2000)})
case("huge-p-warns-and-generates",
     r_big.ok and r_big.codes == ["TH238"]
     and len(r_big.font_bytes) > 0
     and len(r_big.bytecode["A"]) <= 65535,
     f"codes={r_big.codes} glyphbc={len(r_big.bytecode['A'])}")

# --- Modify direct API + source route ---
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    for p, warn in ((184, []), (188, ["TH238"])):
        inp = tmp / f"in{p}.ttf"
        build_outline_font(str(inp), subdiv(p), b"")
        f = TTFont(str(inp))
        f["maxp"].maxStorage = 0
        f.save(str(inp))
        prog = gen.Program(glyphs=[gen.GlyphProgram(
            0x47, ops=[], ignore_dof=True,
            stab=dict(interval=10, select="All",
                      stepping="Discrete", default=32))])
        g = gen.modify_generated(
            inp, tmp / f"out{p}.ttf",
            mp.ModifyConfig(mode="replace"), prog)
        case(f"modify-direct-{p}", g.warnings == warn,
             f"warn={g.warnings}")
        g2 = srcmod.modify_source(
            inp, tmp / f"src{p}.ttf",
            mp.ModifyConfig(mode="replace"),
            'unsafe(AllowCorruptor) glyph("G") { ' + ALIGN + " "
            + STAB + " }")
        case(f"modify-source-{p}", g2.warnings == warn,
             f"warn={g2.warnings}")

# --- wording: spec / diag hint / docs / UNINTEGRATED ---
spec = (_ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md"
        ).read_text()
case("spec-closure-wording",
     # compiler178 F5: aggregate estimate implemented; completion
     # guarantee still not claimed
     "総命令数上限の保証範囲（明文化）" in spec
     and "合算" in spec
     and "完走保証" in spec)
hint = diag_catalog.ENTRIES["TH238"][1]
desc = diag_catalog.Catalog(
    _ROOT / "spec" / "truesharp-spec-7.1.0-rc1-draft.md"
).describe("TH238")
case("diag-catalog-message",
     desc["name"] == "StabAllInstructionCapRisk"
     and "合算推定" in desc["message"], desc["message"][:80])
case("diag-hint-wording",
     "RandomSinglePoint" in hint and "合算" in hint
     and "intervalを見直" not in hint, hint)
readme = (_ROOT / "README.md").read_text()
rel = (_ROOT / "docs" / "release-notes.md").read_text()
case("docs-closure-wording",
     # compiler178 F5 wording
     "総命令数上限の完走保証はなく" in readme
     and "合算推定" in readme
     and "総命令数上限の完走保証はなく" in rel)
case("unintegrated-stab-closed",
     not any("select=All" in u or "TH238" in u
             for u in UNINTEGRATED),
     f"remaining={len(UNINTEGRATED)}")

print(f"{PASS} PASS / {FAIL} FAIL")
sys.exit(1 if FAIL else 0)
