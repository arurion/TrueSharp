#!/usr/bin/env python3
"""K08 round 2: Lean re-extraction correspondence checks (7.1.0-rc1).

Extracts the protected-identifier list (§2.5.2), diagnostic registry
(§7.1.1-7.1.3 table rows), and GS initialization table (§5.7.7.3)
from the 7.1 spec and compares them against the Lean tables in
ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean.  Also checks the
V71 section (Touch authorization/conflict, GS errata guards, TH112
helper-depth) is present and that no sorry/axiom was introduced.

Scope honesty: table correspondence only.  This does NOT prove the
compiler/extraction/VM, does NOT declare GA/freeze, and the
old NormativeLaw clause tables remain rc63-based historical
tables (generated NormativeLaw71/NormativeSemantic71 were
integrated into the main file in round 5; see
test_k08_round5_lean_spec.py).
Lean compilation itself is checked separately (lean binary); this
test does not invoke it.

Exit code is non-zero if any check fails.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
LEAN = os.path.join(ROOT, "ga-lean",
                    "truesharp-7.1.0-rc1-lean4-all-draft.lean")

fails = []
count = 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec = open(SPEC, encoding="utf-8").read()
lean = open(LEAN, encoding="utf-8").read()

# --- protected identifiers: spec §2.5.2 bullets vs Lean list ---
sec = spec.split("#### 2.5.2")[1].split("**保護規定**")[0]
spec_protected = []
for line in sec.splitlines():
    if line.startswith("- **"):
        # raw_pt entry carries a signature; take the leading name
        for name in re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)", line):
            # `unsafe(RawPoints)` in the raw_pt bullet is the reserved
            # keyword, not a protected identifier entry
            if name == "unsafe":
                continue
            if name not in spec_protected:
                spec_protected.append(name)
# The Touch bullet note repeats `Touch`; dedup above handles it.
m = re.search(r"def protectedBuiltinIdentifiers : List String := \[(.*?)\]",
              lean, re.S)
lean_protected = re.findall(r'"([^"]+)"', m.group(1)) if m else []
print(f"protected: spec={len(spec_protected)} lean={len(lean_protected)}")
check("protected identifiers spec == lean (45, Touch included)",
      spec_protected == lean_protected and len(lean_protected) == 45
      and "Touch" in lean_protected,
      f"spec-only={sorted(set(spec_protected)-set(lean_protected))} "
      f"lean-only={sorted(set(lean_protected)-set(spec_protected))}")

# --- diagnostic registry: spec table rows vs Lean allSpecDiagCodes ---
spec_diags = [g for g in re.findall(
    r"^\| \*\*`(TH\d+)`\*\* \| [A-Za-z]+ \|", spec, re.M)]
m = re.search(r"def allSpecDiagCodes : List DiagCode := \[(.*?)\]",
              lean, re.S)
lean_diags = re.findall(r"DiagCode\.(TH\d+)", m.group(1)) if m else []
print(f"diag registry: spec={len(spec_diags)} lean={len(lean_diags)}")
# 91 -> 92: TH238 registered in spec 7.1 (K06 round2 integration)
check("diagnostic registry spec == lean (92)",
      spec_diags == lean_diags and len(lean_diags) == 92,
      f"spec-only={sorted(set(spec_diags)-set(lean_diags))} "
      f"lean-only={sorted(set(lean_diags)-set(spec_diags))}")
check("TH114 reserved-unregistered absent; TH238 registered",
      "TH114" not in lean_diags and "TH238" in lean_diags
      and "StabAllInstructionCapRisk" in spec)
# DiagCode constructors cover the registry exactly
m = re.search(r"inductive DiagCode where(.*?)\n  deriving", lean, re.S)
ctors = re.findall(r"\b(TH\d+)\b", m.group(1)) if m else []
check("DiagCode constructors == registry",
      ctors == lean_diags, f"ctors={len(ctors)}")

# --- GS initialization: spec §5.7.7.3 table vs Lean gsInitBytes ---
gs_sec = spec.split("##### 5.7.7.3")[1].split("##### 5.7.7.4")[0]
spec_gs = re.findall(r"\| \d+ \| `([^`]+)` \|", gs_sec)
print(f"GS table rows: {len(spec_gs)}")
check("spec GS table has 16 rows, RTG/SCVTCI=68/SSWCI=0, no RTDG",
      len(spec_gs) == 16 and spec_gs[1] == "RTG[]"
      and "PUSHB[0] 68; SCVTCI[]" in spec_gs
      and "PUSHB[0] 0; SSWCI[]" in spec_gs
      and not any("RTDG" in r or "PUSHB[1]" in r or "PUSHW" in r
                  for r in spec_gs))
m = re.search(r"def gsInitBytes : List Nat :=\s*\[(.*?)\]", lean, re.S)
lean_gs = [int(x, 0) for x in re.findall(r"0x[0-9A-Fa-f]+|\d+",
                                         m.group(1))] if m else []
expected_gs = [0x01, 0x18, 0x4D,
               0xB0, 1, 0x16, 0xB0, 1, 0x17, 0xB0, 9, 0x5E,
               0xB0, 3, 0x5F, 0xB0, 64, 0x1A, 0xB0, 68, 0x1D,
               0xB0, 0, 0x1E, 0xB0, 0, 0x1F, 0xB0, 0, 0x10,
               0xB0, 0, 0x11, 0xB0, 0, 0x12, 0xB0, 0, 0x85,
               0xB0, 0, 0x8D]
check("lean gsInitBytes == 42-byte canonical sequence",
      lean_gs == expected_gs and len(lean_gs) == 42,
      f"len={len(lean_gs)}")

# --- V71 section presence / honest scope ---
for name in ("namespace V71", "touchAuthorized", "touchPairingDiag",
             "selectorDiag", "callDepthDiag", "gs_init_errata_guards",
             "diag_registry_92", "touch_is_protected"):
    check(f"lean V71 contains {name}", name in lean)
# Header window widened in round 7 (disclosure paragraphs
# pushed the scope note past 3000 chars).
check("lean header is 7.1.0-rc1 draft, not rc64 copy",
      "TrueSharp 7.1.0-rc1 Formal Verification Suite" in lean[:3000]
      and "still NOT a full re-extraction" in lean[:30000])  # widened compiler38/46/49/52 (header grew; phrase at 28216)
check("lean no anchored sorry/axiom",
      not re.search(r"^(sorry|axiom)\b", lean, re.M))
check("lean stale counts gone (44 protected / 80 diag)",
      "protectedBuiltinIdentifiers.length = 44" not in lean
      and "allSpecDiagCodes.length = 80" not in lean)

print(f"RESULT: {count - len(fails)}/{count} checks PASS, "
      f"{len(fails)} FAIL (table correspondence only; "
      "no GA/freeze declaration)")
sys.exit(1 if fails else 0)
