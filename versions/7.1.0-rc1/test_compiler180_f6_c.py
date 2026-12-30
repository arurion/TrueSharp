#!/usr/bin/env python3
"""compiler180 Track C: F6 Lean isolation invariants.

Network-free and build-free: pins the distribution allowlists
(setup.py / MANIFEST.in), the non-guarantee wording in
ga-lean/README.md and the F6 decision record, the absence of
overclaims in the living docs, and the denominator separation
between the main suite and the frozen ga-lean assets.
"""
import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
fails = []
count = 0


def check(cond, label):
    global count
    count += 1
    if not cond:
        fails.append(label)
        print("FAIL", label)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


# --- 1. Distribution allowlists carry no Lean / K08 assets ---
setup_src = read("setup.py")
tree = ast.parse(setup_src)
lists = {}
for node in tree.body:
    if (isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)):
        try:
            lists[node.targets[0].id] = ast.literal_eval(node.value)
        except Exception:
            pass
for name in ("PATCHED_MODULES", "MODIFY_MODULES", "EXAMPLES",
             "CLI_MODULES"):
    check(name in lists and len(lists[name]) > 0,
          f"setup.py allowlist {name} present")
    joined = " ".join(lists.get(name, []))
    check("lean" not in joined and "k08" not in joined
          and "ga-lean" not in joined,
          f"setup.py allowlist {name} has no lean/k08")
check("ga-lean" not in setup_src and ".lean" not in setup_src,
      "setup.py mentions no ga-lean/.lean staging")

manifest_files = []
for line in read("MANIFEST.in").splitlines():
    if line.startswith("include "):
        manifest_files += line.split()[1:]
check(len(manifest_files) > 100, "MANIFEST.in include list non-trivial")
check(not [f for f in manifest_files
           if "lean" in f or "k08" in f or f.startswith("ga-")],
      "MANIFEST.in includes no lean/k08/ga-lean file")
check("ga-lean" not in read("pyproject.toml").lower()
      and ".lean" not in read("pyproject.toml").lower(),
      "pyproject.toml mentions no ga-lean/.lean")

# --- 2. Non-guarantee wording ---
ga = read("ga-lean/README.md")
for phrase in ("非保証・主張対象外の参考資産として隔離・凍結",
               "end-to-end 証明ではない",
               "義務矛盾の不在は未証明",
               "主張しない",
               "正式版配布物（wheel／sdist）には含めない",
               "仕様編集への追随は行わない",
               "分母は ga-lean 系と本体を分けて数える"):
    check(phrase in ga, f"ga-lean/README: {phrase}")

decisions = read("docs/formal-completion-decisions.md")
f6 = decisions.split("## F6", 1)[1].split("## F2", 1)[0]
for phrase in ("義務矛盾の不在は**主張しない**",
               "非保証・主張対象外の",
               "隔離・凍結",
               "正式版配布物には含めない",
               "仕様編集への追随は行わない",
               "裁定済み主張をそのまま引き継がない",
               "本体396", "ga-lean凍結290"):
    check(phrase in f6, f"decisions F6: {phrase}")

# Living docs: unproven + not end-to-end, and no overclaim.
for rel in ("README.md", "LIMITATIONS.md", "docs/release-notes.md"):
    text = read(rel)
    check("義務矛盾の不在は未証明" in text
          or "義務矛盾の不在は**未証明**" in text,
          f"{rel}: K08 absence unproven")
    check("end-to-end" in text, f"{rel}: end-to-end scope stated")
    for overclaim in ("義務矛盾の不在を証明", "義務矛盾はない",
                      "Lean による end-to-end 証明済み",
                      "形式化が完了"):
        check(overclaim not in text, f"{rel}: no overclaim {overclaim}")

# --- 3. Denominator separation (file layout + recorded counts) ---
root_tests = sorted(p.name for p in ROOT.glob("test_*.py"))
check(not [n for n in root_tests if "k08" in n or "lean" in n],
      "no K08/Lean test at working-tree root")
ga_tests = sorted(p.name for p in (ROOT / "ga-lean").glob("test_*.py"))
check(len(ga_tests) >= 290,
      f"ga-lean test files present ({len(ga_tests)} >= frozen 290)")
check(len(list((ROOT / "ga-lean").glob("*.lean"))) >= 1,
      "ga-lean .lean assets stay under ga-lean/")
check(not list(ROOT.glob("*.lean")), "no .lean file at root")
report179 = read("reports/compiler179.md")
check("本体回帰396スイート" in report179
      and "ga-lean 290" in report179 and "分母分離" in report179,
      "compiler179 report records 396 / ga-lean 290 separation")

# --- 4. Spec changes do not inherit K08 adjudication ---
for code in ("TH050", "TH075", "TH239"):
    check(code in ga, f"ga-lean/README non-carryover names {code}")
    check(code in f6, f"decisions F6 non-carryover names {code}")
check("beta2 時点の仕様" in ga, "ga-lean/README: adjudication is beta2 spec")
check("引き継がない" in report179,
      "compiler179 report: changed clauses not carried over")

print(f"{count - len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
