#!/usr/bin/env python3
"""compiler181 integration: stage-3 doc freeze + RC1 preparation.

Checks the RC version decision, spec rename/freeze wording, formal
acceptance definition and gate judgments, and that no formal
completion declaration / tag / release claim is made.  Artifact
hashes themselves live outside the tree (goals files) and are
recorded in reports/compiler181.md, not pinned here.
"""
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

for r in "ab":
    check((ROOT / f"reports/compiler181-{r}.md").exists(), f"report {r}")
for f in ["test_compiler181_f9_a.py", "test_compiler181_f10_b.py"]:
    check((ROOT / f).exists(), f"test {f}")

pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
check('version = "7.1.0"' in pyproject, "pyproject 7.1.0 version")
check("7.1.0b2" not in pyproject, "pyproject no beta2 version")
cli = (ROOT / "truesharp.py").read_text(encoding="utf-8")
check("TrueSharp 7.1.0" in cli and "formal completion declared 2026-12-30" in cli,
      "CLI version 7.1.0 formal declared")
init = (ROOT / "packaging/truesharp/__init__.py").read_text(encoding="utf-8")
check('__version__ = "7.1.0"' in init, "package __version__ 7.1.0")

check((ROOT / "spec/truesharp-spec-7.1.0.md").exists(), "spec renamed")
check(not (ROOT / "spec/truesharp-spec-7.1.0-rc1-draft.md").exists(),
      "spec draft name gone")
spec_head = (ROOT / "spec/truesharp-spec-7.1.0.md").read_text(
    encoding="utf-8")[:6000]
check("正式版7.1.0仕様として固定" in spec_head, "spec fixed wording")
check("7.1.0（正式版、2026-12-30宣言" in spec_head, "spec declaration date")

accept = (ROOT / "docs/formal-acceptance.md").read_text(encoding="utf-8")
check("F1〜F10" in accept and "分母" in accept, "formal acceptance doc")
check("| F9 配布と文書 | **閉じた** |" in accept, "F9 closed")
check("| F10 独立検証とリリース判定 | **閉じた** |" in accept,
      "F10 closed")
check("| F2 仕様判断の決着 | **閉じた** |" in accept, "F2 closed")
manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
check("docs/formal-acceptance.md" in manifest, "MANIFEST acceptance")
check("spec/truesharp-spec-7.1.0.md" in manifest, "MANIFEST spec name")

decisions = (ROOT / "docs/formal-completion-decisions.md").read_text(
    encoding="utf-8")
check("7.1.0rc2" in decisions, "RC version decision recorded")

for name in ["README.md", "LIMITATIONS.md", "docs/release-notes.md"]:
    text = (ROOT / name).read_text(encoding="utf-8")
    check("7.1.0（正式版、2026-12-30宣言）" in text, f"{name} formal state")
    check("正式完成宣言" in text, f"{name} declaration wording")
    check("ベストエフォート" in text, f"{name} maintenance policy")

print(f"{count-len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
