#!/usr/bin/env python3
"""compiler177 system D: formal-completion criteria intake.

Pins the document intake only (no generation semantics, acceptance
range, diagnostic code, or exit-code change):

- docs/formal-completion-criteria.md exists, is the confirmed
  (2026-12-30) criteria with the amendment clauses first, and the
  body reads "1.0" as the formal release per amendment 1 (the
  only remaining "1.0" mentions are inside the amendment itself,
  plus the 7.1.0 version number);
- the amendment key points (version, scope, performance,
  rasterizer, Lean isolation, distribution, no new features,
  freeze granularity, type checking, termination conditions,
  abort path, post-release maintenance, stage order) are present;
- reports/gemini-formal-completion-2026-12-30.md (the Gemini
  judgement record) exists unchanged in place;
- README.md references the criteria once, factually, without
  wording that reads as a formal-completion declaration;
- MANIFEST.in bundles the document into the sdist (so the README
  link resolves there), while setup.py's wheel allowlist stays
  runtime-only and does not stage it.

Counts here are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations

import posixpath
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = []

DOC = ROOT / "docs" / "formal-completion-criteria.md"
GEMINI = ROOT / "reports" / "gemini-formal-completion-2026-12-30.md"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def relative_links(markdown: str):
    text = re.sub(r"```.*?```", "", markdown, flags=re.S)
    targets = re.findall(
        r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)"
        r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)",
        text,
    )
    out = []
    for t in targets:
        t = t.strip("<>")
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", t) or t.startswith("//"):
            continue
        path = urllib.parse.unquote(t.split("#", 1)[0].split("?", 1)[0])
        if path:
            out.append(path)
    return out


def main():
    check("criteria doc exists", DOC.is_file())
    check("gemini judgement record exists", GEMINI.is_file())
    if not DOC.is_file():
        return finish()
    doc = DOC.read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    manifest = (ROOT / "MANIFEST.in").read_text(encoding="utf-8")
    setup = (ROOT / "setup.py").read_text(encoding="utf-8")
    gemini = GEMINI.read_text(encoding="utf-8") if GEMINI.is_file() else ""

    # --- status display: confirmed, not a draft proposal -------
    check("title is confirmed criteria (no draft marker)",
          doc.startswith("# TrueSharp 正式完成基準\n")
          and "（案）" not in doc.splitlines()[0])
    check("status is confirmed 2026-12-30",
          "状態: **確定（2026-12-30）。**" in doc
          and "「修正して採用」を本人が採用した" in doc)
    check("intake provenance and non-declaration noted",
          "取り込み: compiler177 系統D（正式完成Track第0段階）" in doc
          and "reports/gemini-formal-completion-2026-12-30.md" in doc
          and "本書の確定は正式完成の宣言ではない" in doc)
    check("amendment clauses take priority",
          "## 確定版への修正条項（Gemini判断、本人採用 2026-12-30）" in doc
          and "以下は本文の該当箇所に優先する" in doc)

    # --- amendment key points -----------------------------------
    key_points = [
        ("amendment 1 version 7.1.0 or 8.0.0",
         "`7.1.0`、非互換整理を含むなら" in doc
         and "`8.0.0` とし、第0段階で決める" in doc
         and "本文中の「1.0」は" in doc
         and "「正式版」と読み替える" in doc),
        ("amendment 2 scope limited to glyf/CLI/UPEM 2048",
         "単一 `glyf`／CLI／Standalone UPEM 2048" in doc
         and "敵対的Pythonオブジェクト上書き" in doc
         and "信頼境界外" in doc),
        ("amendment 3 no strict performance guarantee",
         "厳密な性能保証は置かない" in doc
         and "暴走防止の安全上限" in doc),
        ("amendment 4 FreeType only",
         "FreeTypeのみ（検証した版範囲を明記）" in doc),
        ("amendment 5 Lean isolated, K08 not claimed",
         "正式版の必須ゲートから外し" in doc
         and "参考資産として隔離・凍結する" in doc
         and "義務矛盾不在を" in doc
         and "裁定済み事実と未証明を明記" in doc),
        ("amendment 6 GitHub Release only, no PyPI condition",
         "GitHub Releaseのみ。PyPIは正式版の条件にしない" in doc),
        ("amendment 7 no height selector / string literals",
         "高さセレクタと文字列リテラルは追加しない" in doc),
        ("amendment 8 freeze granularity is contract surface",
         "診断コードID・終了コード・" in doc
         and "単一エラー時の発火条件という契約面に絞る" in doc),
        ("amendment 9 no AST rewrite, fail-closed",
         "ASTベース化の大改修は対象外" in doc
         and "fail-closed化" in doc),
        ("amendment 10 fixed-seed termination conditions",
         "固定" in doc and "シード・固定件数・固定回数" in doc
         and "トリアージ規則を先に決める" in doc),
        ("amendment 11 abort path back to F1",
         "対応範囲外へ移してF1に戻すか、判断を仰ぐ" in doc),
        ("amendment 12 best-effort maintenance",
         "ベストエフォート／不具合修正中心" in doc
         and "次期版の約束はない" in doc),
        ("amendment 13 stage order 0 to 3",
         "第0段階（契約と方針の" in doc
         and "第3段階（文書凍結・RC・独立検証）の順で進める" in doc),
    ]
    for name, ok in key_points:
        check(name, ok)

    # --- gates F1-F10 all present -------------------------------
    for n in range(1, 11):
        check(f"gate F{n} heading present",
              re.search(rf"^### F{n}\. ", doc, flags=re.M) is not None)

    # --- "1.0" read as formal release outside the amendment ----
    amend_start = doc.index("## 確定版への修正条項")
    body_start = doc.index("## 定義")
    outside = doc[:amend_start] + doc[body_start:]
    stray = [ln for ln in outside.splitlines()
             if "1.0" in ln.replace("7.1.0", "")]
    check("no bare 1.0 outside amendment clauses", not stray,
          "; ".join(stray))
    check("formal-release wording in definition and judgement",
          "**TrueSharp 正式版（正式完成）**" in doc
          and "「TrueSharp 正式版（正式完成）」と宣言できる" in doc
          and "1つでも未了なら宣言しない" in doc)
    check("decided questions marked decided",
          "## 本人に決めてほしいこと（修正条項で決定済み）" in doc
          and "未決事項ではない" in doc)

    # --- gemini record ------------------------------------------
    check("gemini record is the adopt-with-amendments judgement",
          "修正して採用" in gemini and "2026-12-30" in gemini)

    # --- README reference: once, factual, no declaration --------
    link = "[`docs/formal-completion-criteria.md`]" \
           "(docs/formal-completion-criteria.md)"
    check("README references criteria exactly once",
          readme.count(link) == 1)
    # compiler183: declaration made 2026-12-30 with owner approval.
    check("README states formal declaration",
          "TrueSharp 7.1.0（正式版、2026-12-30宣言）" in readme)

    # --- no exaggerated / declaration wording -------------------
    forbidden = [
        "正式完成しました", "正式完成した",
        "GAを宣言", "GA です", "完全版です", "証明済みです",
        "end-to-end 証明済み", "義務矛盾不在を証明",
    ]
    for phrase in forbidden:
        check(f"no exaggerated wording {phrase!r}",
              phrase not in doc and phrase not in readme)

    # --- packaging: sdist yes, wheel allowlist unchanged --------
    check("MANIFEST.in bundles criteria doc for sdist",
          "include docs/formal-completion-criteria.md" in manifest)
    check("setup.py wheel allowlist does not stage criteria doc",
          "formal-completion-criteria" not in setup)

    # --- links inside the criteria doc resolve in the tree ------
    dangling = []
    for target in relative_links(doc):
        resolved = posixpath.normpath(
            posixpath.join("docs", target))
        if not (ROOT / resolved).exists():
            dangling.append(target)
    check("criteria doc relative links resolve", not dangling,
          "; ".join(dangling))

    return finish()


def finish():
    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_compiler177_docs_d: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
