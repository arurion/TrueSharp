#!/usr/bin/env python3
"""compiler180 integration: stage-2 (F7/F8/F6) gate progress recorded."""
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

for r in "abc":
    check((ROOT / f"reports/compiler180-{r}.md").exists(), f"report {r}")
for f in ["test_compiler180_f7_a.py", "test_compiler180_f8_b.py",
          "test_compiler180_f6_c.py"]:
    check((ROOT / f).exists(), f"test {f}")

f7 = (ROOT / "docs/f7-font-fuzz-corpus.md").read_text(encoding="utf-8")
check("2026123007" in f7 and "1,200" in f7, "F7 fixed seed/count kept")
check("実行済み" in f7 or "実行結果" in f7, "F7 execution recorded")

compat = (ROOT / "docs/compatibility.md").read_text(encoding="utf-8")
check("3.13" in compat and "非推奨" in compat, "compatibility doc")
pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
check('requires-python = ">=3.10,<3.14"' in pyproject,
      "requires-python upper bound")
check('"fonttools>=4.46,<4.70"' in pyproject, "fonttools upper bound")
manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
check("docs/compatibility.md" in manifest, "MANIFEST compatibility")

for name in ["README.md", "LIMITATIONS.md", "docs/release-notes.md"]:
    text = (ROOT / name).read_text(encoding="utf-8")
    check("非保証・主張対象外の参考資産として" in text
          and "隔離・凍結" in text, f"{name} Lean isolation stated")
    check("正式完成しました" not in text and "GA宣言" not in text,
          f"{name} no completion declaration")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("docs/compatibility.md" in readme, "README compatibility link")
check("3.13.18 は Modify 1ケースのみ" not in readme,
      "README no stale 3.13 claim")
lim = (ROOT / "LIMITATIONS.md").read_text(encoding="utf-8")
check("3.13.18 は Modify 1ケース" not in lim,
      "LIMITATIONS no stale 3.13 claim")

print(f"{count-len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
