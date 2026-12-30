#!/usr/bin/env python3
"""compiler178 integration: stage-1 front half gate progress recorded."""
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
    check((ROOT / f"reports/compiler178-{r}.md").exists(), f"report {r}")
for f in ["test_compiler178_f2_a.py", "test_compiler178_f3_b.py",
          "test_compiler178_f5_c.py", "test_compiler178_f4_d.py"]:
    check((ROOT / f).exists(), f"test {f}")
check((ROOT / "kit/patched/ins_estimate.py").exists(), "ins_estimate")
man = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
check("include kit/patched/ins_estimate.py" in man, "MANIFEST ins_estimate")

spec = (ROOT / "spec/truesharp-spec-7.1.0-rc1-draft.md").read_text(
    encoding="utf-8")
check("合算推定（compiler178" in spec, "spec aggregate estimate")  # compiler179: TH239 wording
check("完走保証" in spec, "spec no completion guarantee wording")
lim = (ROOT / "LIMITATIONS.md").read_text(encoding="utf-8")
check("unsafe" in lim, "LIMITATIONS unsafe boundary")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("総命令数上限の完走保証はなく" in readme, "README F5 wording")
for s in ["正式完成しました", "GA宣言"]:
    check(s not in lim and s not in readme, f"no declaration {s!r}")

print(f"{count-len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
