#!/usr/bin/env python3
"""compiler177 integration: stage-0 decisions are recorded and docs agree."""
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

dec = (ROOT / "docs/formal-completion-decisions.md").read_text(encoding="utf-8")
for s in ["正式版の版番号は **`7.1.0`**", "1.0.0` へは落とさない",
          "信頼境界外", "カラーグリフへの幾何操作は対象外",
          "Python: 3.10〜3.12", "義務矛盾の不在は**主張しない**",
          "隔離・凍結", "高さセレクタ", "文字列リテラル",
          "台帳総数21件", "strict_types` は既定化しない",
          "正式完成宣言（compiler183、2026-12-30）"]:
    check(s in dec, f"decisions contains {s!r}")
for s in ["正式完成しました", "GA宣言", "全FAIL解消"]:
    check(s not in dec, f"decisions lacks {s!r}")

lean = (ROOT / "ga-lean/README.md").read_text(encoding="utf-8")
check("非保証・主張対象外" in lean and "隔離・凍結" in lean, "ga-lean isolation")
check("end-to-end 証明ではない" in lean, "ga-lean claim scope")

for name in ["README.md", "LIMITATIONS.md", "docs/release-notes.md"]:
    t = (ROOT / name).read_text(encoding="utf-8")
    check("カラー／SVG フォントは `TH070` で停止" not in t
          and "カラー／SVG\n  フォントは `TH070`" not in t,
          f"{name} color wording fixed")
    check("カラーグリフへの幾何操作は対象外" in "".join(t.split()), f"{name} color scope")

status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
check("現状の正ではない" in status, "STATUS stale note")
man = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
check("include docs/formal-completion-decisions.md" in man, "MANIFEST decisions")
check("include docs/formal-completion-criteria.md" in man, "MANIFEST criteria")
gem = ROOT / "reports/gemini-formal-completion-2026-12-30.md"
check(gem.exists() and "修正して採用" in gem.read_text(encoding="utf-8"),
      "gemini record present")
for r in "abcd":
    check((ROOT / f"reports/compiler177-{r}.md").exists(), f"report {r}")

print(f"{count-len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
