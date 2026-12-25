#!/usr/bin/env python3
"""K08: GA/Lean correspondence checks against the 7.1.0-rc1 inputs.

Written fresh for the 7.1.0-rc1 workspace (ga-lean/ GA report draft +
Lean draft copy, spec header 7.1.0-rc1).  It does not reuse or relax
the rc64-only test_fail11_group3 expectations; every expectation below
is derived from the current 7.1 inputs and fails loudly when they
drift (e.g. a spec edit that leaves the recorded SHA-256 stale).

Scope: traceability and honest-scope wording only.  This test does
NOT declare GA/freeze, does NOT show that the inherited rc64 numbers
were reproduced against the 7.1 spec, and its result must NOT be
counted into any acceptance tally.  The 14 driver-missing /
no-GA-number rows stay explicitly unfilled (K08 inventory in
progress); passing here means the report says so consistently, not
that the rows were filled.

Exit code is non-zero if any check fails.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
GA = os.path.join(ROOT, "ga-lean", "GA-readiness-report-7.1.0-rc1-draft.md")
LEAN = os.path.join(ROOT, "ga-lean", "truesharp-7.1.0-rc1-lean4-all-draft.lean")

fails = []
count = 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --- inputs exist (missing inputs are FAIL, never a crash or a skip) ---
for label, path in (("spec", SPEC), ("GA report", GA), ("Lean", LEAN)):
    check(f"input exists: {label}", os.path.isfile(path), path)
spec = read(SPEC) if os.path.isfile(SPEC) else ""
ga = read(GA) if os.path.isfile(GA) else ""
lean = read(LEAN) if os.path.isfile(LEAN) else ""

# --- spec header is the 7.1.0-rc1 draft, unfrozen, not a GA declaration ---
head = "\n".join(spec.splitlines()[:10])
check("spec header version 7.1.0-beta2", "**バージョン**: 7.1.0-beta2" in head and "beta2準備中" in head and "現時点では宣言していない" in head)
check("spec header not rc64 version", "**バージョン**: 7.0.0-rc64" not in head)
check("spec header freeze date undetermined", "**凍結日**: 未確定" in head)
check("spec header no fabricated freeze date",
      not re.search(r"\*\*凍結日\*\*: \d{4}-", head))
check("spec header says not a GA declaration", "GA宣言ではない" in head)
check("spec header profiles", "Standalone Profile" in head
      and "Modify Profile" in head)

# --- GA report header: target version, filenames, real hashes ---
check("GA title is 7.1.0-rc1 draft",
      ga.startswith("# TrueSharp 7.1.0-rc1 GA 検証報告（ドラフト）"))
check("GA target version 7.1.0-rc1", "対象版: TrueSharp 7.1.0-rc1" in ga)
check("GA target is not rc64",
      "対象版: TrueSharp 7.0.0-rc64" not in ga)
check("GA spec filename", "spec/truesharp-spec-7.1.0-rc1-draft.md" in ga)
check("GA lean filename",
      "ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean" in ga)
for label, path in (("spec", SPEC), ("lean", LEAN)):
    digest = sha256(path) if os.path.isfile(path) else f"missing: {path}"
    check(f"GA recorded {label} SHA-256 matches current file",
          digest in ga, digest)
check("GA report freeze date undetermined",
      "報告日（凍結日）: 未確定" in ga)
check("GA no fabricated report freeze date",
      bool(ga) and not re.search(r"報告日（凍結日）: \d{4}-", ga))
check("GA draft update date recorded",
      bool(re.search(r"報告ドラフト更新日: \d{4}-\d{2}-\d{2}", ga)))

# --- honest scope: not a GA declaration, Lean re-extracted (not
# full), proof limited.  Premises updated in round2 integration:
# the Lean file is no longer an unchanged rc64 copy (K08 round2
# re-extraction + TH238 registry follow-up, 92 codes). ---
check("GA says it is not a GA declaration", "GA宣言文面ではない" in ga
      and "GA宣言ではない" in ga)
check("GA no affirmative GA/freeze declaration",
      not re.search(r"GAを宣言する|凍結を宣言する|GA宣言を行う|凍結を決定した", ga))
check("GA discloses Lean re-extracted, not full",
      "7.1再抽出済み" in ga and "全面再抽出ではない" in ga)
check("GA discloses TH238 registry follow-up (92 codes)",
      "診断登録92件" in ga and "TH238" in ga)
check("GA discloses inherited rc64 record",
      "rc64時点の検証記録を継承" in ga
      and "7.1仕様に対して再現した結果として読んではならない" in ga)
check("GA proof scope limited",
      "内部整合性検査に限定" in ga
      and "仕様全体の1対1形式化でも" in ga
      and "end-to-end証明でもない" in ga)
# Round5: generated tables embedded into main Lean, old
# NormativeLaw retained as historical table; still not full.
check("GA 7.1 Lean full re-extraction not done",
      "旧 `NormativeLaw` は歴史表として残置" in ga
      and "全面形式化でもない" in ga)

# --- section 2 rows vs correspondence table rows ---
sec2 = ga.split("## 2.")[1].split("## 3.")[0] \
    if "## 2." in ga and "## 3." in ga else ""
sec2_rows = [r.split("|")[1].strip() for r in sec2.splitlines()
             if r.startswith("| ") and "領域" not in r and "---" not in r]
corr = ga.split("### §2数値と現行キットの対応表")[1] \
    if "### §2数値と現行キットの対応表" in ga else ""
corr_rows = []
for r in corr.splitlines():
    if r.startswith("| ") and "§2の領域" not in r and "---" not in r:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells) == 4:
            corr_rows.append(cells)
check("section2 row count is 24", len(sec2_rows) == 24, str(len(sec2_rows)))
check("correspondence row count equals section2",
      len(corr_rows) == len(sec2_rows) and len(corr_rows) == 24,
      f"corr={len(corr_rows)} sec2={len(sec2_rows)}")
check("correspondence regions match section2 in order",
      bool(corr_rows) and [c[0] for c in corr_rows] == sec2_rows,
      "" if [c[0] for c in corr_rows] == sec2_rows
      else f"{[c[0] for c in corr_rows]} vs {sec2_rows}")
check("every correspondence row states driver and verdict",
      bool(corr_rows) and all(c[2] and c[3] for c in corr_rows))

verdicts = [c[3] for c in corr_rows]
n_ok = sum(v.startswith("対応あり") for v in verdicts)
n_partial = sum(v.startswith("部分対応") for v in verdicts)
missing_rows = [c[0] for c, v in zip(corr_rows, verdicts)
                if not v.startswith(("対応あり", "部分対応"))]
print(f"verdict tally: 対応あり={n_ok} 部分対応={n_partial} "
      f"ドライバ欠落/GA数値なし={len(missing_rows)} 全{len(verdicts)}行")
check("verdict tally is 2/8/14 of 24",
      (n_ok, n_partial, len(missing_rows), len(verdicts)) == (2, 8, 14, 24),
      f"{n_ok}/{n_partial}/{len(missing_rows)}/{len(verdicts)}")

# --- the 14 rows are named explicitly, in order, as K08 inventory ---
inv = ""
if "### ドライバ欠落／GA数値なし14行の一覧（K08棚卸し中）" in ga:
    inv = ga.split("### ドライバ欠落／GA数値なし14行の一覧（K08棚卸し中）")[1]
    inv = inv.split("\n検証対象")[0]
inv_rows = re.findall(r"^- `([^`]+)`$", inv, re.M)
check("14-row inventory lists exactly the missing rows in order",
      inv_rows == missing_rows and len(inv_rows) == 14,
      f"inventory={inv_rows} missing={missing_rows}")
check("14 rows stated as K08 inventory in progress",
      "14行はK08で棚卸し中" in ga and "K08で棚卸し中であり" in ga)
check("14 rows kept outside claim scope, unfilled",
      "主張範囲外・未補填" in ga
      and "数値を捏造して対応付けない" in ga)
check("partial/missing rows not counted as reproduced or acceptance",
      "GA数値を再現したものとして数えてはなら" in ga
      and "受け入れハーネスの集計へも算入しない" in ga)

# --- Lean file: present, non-trivial, declaration count snapshot ---
# Anchored-keyword count is an approximation (not a Lean parser); the
# exact snapshot pins the re-extracted 7.1 Lean draft so any future
# Lean edit must update this test and the GA report together.
# Snapshot updated in round2 integration (was 253/458/51/37/1=800
# for the unchanged rc64 copy; V71 section + TH238 follow-up) and
# in round5 integration (816 -> 849: generated NormativeLaw71 +
# NormativeSemantic71 tables embedded verbatim into the main file;
# reports/round5-lean-spec.md), in round6 (849 -> 862:
# subject/condition/code-less candidate layer, theorem +4/def +9;
# reports/round6-k08.md), in round7 (862 -> 871:
# generic/surface candidate layer, theorem +3/def +6;
# reports/round7-k08.md) and in round9 (871 -> 883:
# ambiguous-form layer, theorem +4/def +7/structure +1;
# reports/round9-k08.md) and in round10 (883 -> 894:
# weak/rare ambiguous channels, theorem +4/def +7;
# reports/round10-k08.md) and in round11 (894 -> 905:
# surface-overflow signal subset, theorem +3/def +8;
# reports/round11-k08.md).
decl = {kw: len(re.findall(rf"^{kw}\b", lean, re.M))
        for kw in ("theorem", "def", "inductive", "structure", "abbrev")}
total_decl = sum(decl.values())
print(f"Lean anchored declarations (approx): {decl} total={total_decl} "
      f"lines={len(lean.splitlines())} bytes={len(lean.encode('utf-8'))}")
check("Lean declaration snapshot (theorem/def/inductive/structure/abbrev)",
      decl == {"theorem": 295, "def": 512, "inductive": 54,
               "structure": 43, "abbrev": 1},
      str(decl))
check("Lean declaration total approx 905", total_decl == 905, str(total_decl))
check("Lean no anchored sorry/axiom",
      not re.search(r"^(sorry|axiom)\b", lean, re.M))
# Header window widened in round6 and again in round7: the
# disclosure paragraphs pushed the scope note past 4000 chars.
check("Lean header is 7.1 draft with honest scope note",
      "TrueSharp 7.1.0-rc1 Formal Verification Suite" in lean[:2000]
      and "still NOT a full re-extraction" in lean[:15000]
      and "not a one-to-one" in lean[:15000])

print(f"RESULT: {count - len(fails)}/{count} checks PASS, {len(fails)} FAIL"
      " (traceability only; no GA/freeze declaration; "
      "14 rows remain unfilled)")
sys.exit(1 if fails else 0)
