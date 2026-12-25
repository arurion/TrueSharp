#!/usr/bin/env python3
"""Compiler round 59 (compiler61): Apache-2.0 license application.
Mechanical checks: LICENSE full text + copyright holder, NOTICE,
pyproject license metadata, README/release-notes statements,
output-font rights exclusion, sdist MANIFEST inclusion.
Counts here are this suite only; do not add to acceptance headline.
Not a GA/freeze/completion declaration."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = []

def check(name, cond):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name}")

lic = (ROOT / "LICENSE").read_text(encoding="utf-8") if (ROOT/"LICENSE").exists() else ""
notice = (ROOT / "NOTICE").read_text(encoding="utf-8") if (ROOT/"NOTICE").exists() else ""
readme = (ROOT / "README.md").read_text(encoding="utf-8")
notes = (ROOT / "docs/release-notes.md").read_text(encoding="utf-8")
manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

check("LICENSE exists with copyright holder arurion",
      lic.startswith("Copyright 2026 arurion"))
for token in ["Apache License", "Version 2.0, January 2004",
              "TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION",
              "Grant of Copyright License", "Grant of Patent License",
              "Redistribution", "Disclaimer of Warranty",
              "Limitation of Liability", "END OF TERMS AND CONDITIONS"]:
    check(f"LICENSE full text contains {token}", token in lic)
check("NOTICE names TrueSharp and arurion",
      "TrueSharp" in notice and "Copyright 2026 arurion" in notice)
check("NOTICE excludes output fonts",
      "not covered by" in notice and "output fonts" in notice)
check("pyproject license metadata Apache-2.0",
      'license = {text = "Apache-2.0"}' in pyproject)
check("pyproject Apache classifier",
      "License :: OSI Approved :: Apache Software License" in pyproject)
check("pyproject still Private :: Do Not Upload",
      "Private :: Do Not Upload" in pyproject)
check("MANIFEST.in includes LICENSE NOTICE",
      "include LICENSE NOTICE" in manifest)
check("README states Apache-2.0 with LICENSE link",
      "Apache-2.0" in readme and "[`LICENSE`](LICENSE)" in readme)
check("README excludes generated/modified font rights",
      "生成・改造したフォントの権利は利用者に帰属し" in readme
      and "本ライセンスの対象外" in readme)
check("README no stale license-undeclared claim",
      "ライセンスは未宣言" not in readme)
check("release-notes states Apache-2.0 decision",
      "ライセンスは Apache-2.0 です（2026-12-20 決定" in notes)
check("release-notes excludes output font rights",
      "生成・改造したフォントの権利は利用者に帰属し" in notes)
check("release-notes no stale license-undeclared claim",
      "ライセンスは未宣言" not in notes)
check("release-notes states beta2 version in preparation, not declared",
      "版番号は 7.1.0-beta2" in notes
      and "beta2 宣言ではありません" in notes
      and "遡及適用は未決定" in notes)

print(f"{sum(RESULTS)}/{len(RESULTS)} PASS")
raise SystemExit(0 if all(RESULTS) else 1)
