#!/usr/bin/env python3
"""Compiler round 58 (compiler60): practical-beta criteria B1/B3/B4/B5
documentation gates. Mechanical checks that the README head summary,
release-notes draft, public-API boundary and measured Python range
stay stated and do not regress to stale claims.
Counts here are this suite only; do not add to acceptance headline.
Not a GA/freeze/completion declaration."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = []

def check(name, cond):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name}")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
notes_path = ROOT / "docs/release-notes.md"
notes = notes_path.read_text(encoding="utf-8") if notes_path.exists() else ""
manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
tutorial = (ROOT / "docs/tutorial.md").read_text(encoding="utf-8")
cli_ref = (ROOT / "docs/cli-reference.md").read_text(encoding="utf-8")
development = (ROOT / "docs/development.md").read_text(encoding="utf-8")
cfg_example = (ROOT / "examples/truesharp.toml.example").read_text(encoding="utf-8")

# B3: limitation summary near README head (before install section)
head = readme.split("## インストール")[0]
check("B3 README head has scope/limitations summary section",
      "## 対応・保証範囲と制限（要約）" in head)
for token in ["TH070", "TH067", "TH032", "TH073", "TH238",
              "DSIG", "暗号検証はしません", "プレースホルダ",
              "性能保証はありません"]:
    check(f"B3 README head lists {token}", token in head)

# B4: formal 7.1.0 declared 2026-12-30, scope limited to the
# current glyf/CLI; proof incompleteness still stated
for token in ["7.1.0（正式版）",
              "TrueSharp 7.1.0（正式版、2026-12-30宣言）",
              "対応範囲は現行 `glyf`／CLI 限定", "診断契約面",
              "破壊的に変更しません",
              "義務矛盾の不在は未証明", "end-to-end 証明は未完",
              "次期版の約束はありません"]:
    check(f"B4 README head states {token}", token in head)
for token in ["実用ベータ", "GA ではありません", "破壊的変更",
              "義務矛盾の不在は未証明", "end-to-end 証明は未完"]:
    check(f"B4 release-notes states {token}", token in notes)
check("B4 release-notes exists and is linked from README",
      notes_path.exists() and "docs/release-notes.md" in readme)
check("B4 release-notes in sdist MANIFEST.in",
      "docs/release-notes.md" in manifest)
check("B4 release-notes states beta2 declared, beta1/public decided, license Apache-2.0",
      "7.1.0-beta2" in notes and "保守移行点" in notes
      and "完全版ではありません" in notes
      and "Apache-2.0" in notes
      and "公開して 7.1.0-beta1" in notes)

# B5: public API boundary
for token in ["公開 API は CLI と TrueSharp ソース言語だけ",
              "generate.Program", "内部 API", "strict_types=True",
              "実験的扱い"]:
    check(f"B5 README states {token}", token in readme)
check("B5 release-notes states public API boundary",
      "公開 API は **CLI" in notes and "内部 API" in notes)
check("B5 development doc states public API boundary",
      "公開 API は CLI とソース言語のみ" in development)

# B1: measured Python range; no stale unverified claims
check("B1 requires-python >=3.10,<3.14 (F8 compiler180)",
      'requires-python = ">=3.10,<3.14"' in pyproject)
for doc_name, doc in [("README", readme), ("tutorial", tutorial),
                      ("cli-reference", cli_ref),
                      ("development", development),
                      ("release-notes", notes)]:
    check(f"B1 {doc_name} records 3.10.22 measurement", "3.10.22" in doc)
    check(f"B1 {doc_name} has no stale 3.10/3.11-unverified claim",
          "3.10／3.11 は未検証" not in doc
          and "3.10/3.11\n実機は未検証" not in doc
          and "tomli` 経路は未検証" not in doc
          and "tomli 経路も未実測" not in doc)
check("B1 config example no longer claims Python 3.11+ required",
      "Requires Python 3.11+" not in cfg_example and "tomli" in cfg_example)
check("B1 3.14+ outside claim is stated, not silently claimed",
      "3.14 以降は主張外" in readme
      and ("3.14 以降は未検証" in notes
           or "3.14 以降は主張外" in notes))

print(f"== {sum(RESULTS)}/{len(RESULTS)} PASS")
raise SystemExit(0 if all(RESULTS) else 1)
