#!/usr/bin/env python3
"""compiler179 integration: stage-1 back half gate progress recorded."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent
fails = []
count = 0
def check(cond, label):
    global count
    count += 1
    if not cond:
        fails.append(label)
        print("FAIL", label)

for r in "abcd":
    check((ROOT / f"reports/compiler179-{r}.md").exists(), f"report {r}")
for f in ["test_compiler179_f3_a.py", "test_compiler179_f4_b.py",
          "test_compiler179_f5_c.py", "test_compiler179_f7_d.py"]:
    check((ROOT / f).exists(), f"test {f}")
check((ROOT / "docs/f7-font-fuzz-corpus.md").exists(), "F7 design doc")
f7 = (ROOT / "docs/f7-font-fuzz-corpus.md").read_text(encoding="utf-8")
check("2026123007" in f7, "F7 fixed seed")
check("1,200" in f7, "F7 fixed count")

spec = (ROOT / "spec/truesharp-spec-7.1.0-rc1-draft.md").read_text(
    encoding="utf-8")
check("TH075" in spec and "ExtractionWorkLimitExceeded" in spec,
      "spec TH075")
check("TH239" in spec and "InstructionCapRiskAggregate" in spec,
      "spec TH239")
check("臨界集合の完全性は未証明" in spec, "spec critical-set unproven")
lim = (ROOT / "LIMITATIONS.md").read_text(encoding="utf-8")
check("TH075" in lim and "TH239" in lim, "LIMITATIONS TH075/TH239")
check("94" in lim, "LIMITATIONS 94 codes")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
for s in ["正式完成しました", "GA宣言"]:
    check(s not in lim and s not in readme, f"no declaration {s!r}")

print(f"{count-len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
