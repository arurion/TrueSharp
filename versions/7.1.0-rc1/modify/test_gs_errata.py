"""Gemini errata: GS_INIT == RestoreDefaultGS (42B)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import modify_proto as mp
from fullpath import restore_default_gs

fails = 0
def check(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails += 1

check("GS_INIT 42B", len(mp.GS_INIT) == 42)
check("GS_INIT == RestoreDefaultGS", mp.GS_INIT == restore_default_gs())
check("RTG 0x18 present, RTDG 0x3D absent",
      0x18 in mp.GS_INIT and 0x3D not in mp.GS_INIT)
check("SCVTCI=68", bytes([0xB0, 68, 0x1D]) in mp.GS_INIT)
check("SSWCI=0", bytes([0xB0, 0, 0x1E]) in mp.GS_INIT)
check("no PUSHW opcode 0xB8", 0xB8 not in mp.GS_INIT)
spec = (Path(__file__).parent.parent / "spec" /
        "truesharp-spec-7.1.0-rc1-draft.md").read_text()
prof = (Path(__file__).parent / "modify-profile.md").read_text()
for name, text in (("spec", spec), ("profile", prof)):
    check(f"{name} table RTG", "| `RTG[]` |" in text)
    check(f"{name} table no RTDG row", "| `RTDG[]` |" not in text)
    check(f"{name} table SCVTCI 68", "`PUSHB[0] 68; SCVTCI[]`" in text)
    check(f"{name} table SSWCI 0", "`PUSHB[0] 0; SSWCI[]`" in text)
print(f"fails={fails}")
sys.exit(1 if fails else 0)
