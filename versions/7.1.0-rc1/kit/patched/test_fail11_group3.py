#!/usr/bin/env python3
"""fail11 group3 (G06/I09/J01/J02) mechanical cross-checks.

Checks traceability only: target version/date/hash placeholders, numbering
correspondence between GA section 1 and spec changelog rc64, and the
GA section 2 vs kit driver correspondence table (I09). It does NOT declare
GA/freeze, does NOT fill in the undetermined freeze date or frozen hashes,
and its results must NOT be counted into the acceptance 31.
Exit code is non-zero if any check fails (including stale snapshot hashes
after later edits, which must then be recomputed).

RC64-ONLY (user decision 2026-12-18, K05-3): this test checks the
rc64 revision workspace layout (ga-lean/ GA report + Lean draft,
pre-freeze header expectations).  The 7.1.0-rc1 workspace has no
ga-lean/ inputs and its spec header is 7.1.0-rc1, so group3 is
excluded from the 7.1 regression set.  The file is kept, not
deleted, and no expectation is relaxed: set TS_RUN_RC64_GROUP3=1 to
run the original checks (in this workspace they FAIL on the missing
rc64 inputs / 7.1 header, which is the recorded reason for the
exclusion, not a pass).  A 7.1 GA/Lean correspondence test, if
wanted, belongs to K08 and must be written against 7.1 inputs.
"""
import hashlib
import os
import re
import sys

if os.environ.get("TS_RUN_RC64_GROUP3") != "1":
    print("SKIP test_fail11_group3: rc64-only test, excluded from "
          "the 7.1.0-rc1 regression set (no ga-lean/ inputs in "
          "this workspace; spec header is 7.1.0-rc1). "
          "Set TS_RUN_RC64_GROUP3=1 to run the original checks.")
    sys.exit(0)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
GA = os.path.join(ROOT, "ga-lean", "GA-readiness-report-rc64-draft.md")
LEAN = os.path.join(ROOT, "ga-lean", "truesharp-rc64-lean4-all-draft.lean")
KIT = os.path.join(ROOT, "kit", "patched")
ORIG_HASHES = os.path.join(ROOT, "reports", "original-hashes.txt")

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
        h.update(f.read())
    return h.hexdigest()


spec = read(SPEC)
# 7.1.0-rc1 workspace has no ga-lean/ inputs (GA report / Lean draft were
# rc64-revision artifacts and were not copied).  Missing inputs must surface
# as FAIL checks below, not as a FileNotFound crash; no expectation is
# relaxed and no GA/Lean file is fabricated or borrowed from rc64.
ga = read(GA) if os.path.exists(GA) else ""
check("G06 GA input exists", os.path.exists(GA), GA)
check("G06 Lean input exists", os.path.exists(LEAN), LEAN)
head = "\n".join(spec.splitlines()[:10])

# --- J01: spec header version/date/profile, freeze date not fabricated ---
check("J01 version", "**バージョン**: 7.0.0-rc64" in head)
check("J01 creation date kept", "**作成日**: 2026-12-14" in head)
m = re.search(r"\*\*最終更新日\*\*: (\d{4}-\d{2}-\d{2})（改訂ドラフトの更新日であり、凍結日ではない）", head)
check("J01 final-update date is draft date", bool(m), m.group(1) if m else "not found")
check("J01 freeze date undetermined", "**凍結日**: 未確定" in head)
check("J01 no fabricated freeze date",
      not re.search(r"\*\*凍結日\*\*: \d{4}-", head))
check("J01 profiles", "Standalone Profile" in head and "Modify Profile" in head)

# --- G06: GA header target version/date/hash traceability ---
check("G06 target version", "対象版: TrueSharp 7.0.0-rc64" in ga)
check("G06 spec draft filename", "spec/truesharp-spec-7.1.0-rc1-draft.md" in ga
      and os.path.exists(SPEC))
check("G06 lean draft filename", "ga-lean/truesharp-rc64-lean4-all-draft.lean" in ga
      and os.path.exists(LEAN))
for label, path in (("spec", SPEC), ("lean", LEAN)):
    digest = sha256(path) if os.path.exists(path) else f"missing: {path}"
    check(f"G06 {label} snapshot hash matches current draft", digest in ga, digest)
check("G06 frozen hashes undetermined",
      ga.count("凍結版は未確定") >= 2 and "本報告自身の SHA-256" in ga)
check("G06 report freeze date undetermined", "報告日（凍結日）: 未確定" in ga)
check("G06 no fabricated report date",
      bool(ga) and not re.search(r"報告日（凍結日）: \d{4}-", ga))
m2 = re.search(r"報告ドラフト更新日: (\d{4}-\d{2}-\d{2})", ga)
check("G06/J01 draft dates agree",
      bool(m and m2) and m.group(1) == m2.group(1),
      f"spec={m.group(1) if m else '?'} ga={m2.group(1) if m2 else '?'}")

# --- J02/G06: numbering sequences and correspondence ---
sec1 = ga.split("## 1.")[1].split("## 2.")[0] if "## 1." in ga and "## 2." in ga else ""
ga_nums = [int(x) for x in re.findall(r"^\| (\d+) \|", sec1, re.M)]
check("J02 GA section1 number sequence", ga_nums == [1, 2, 3, 4, 5, 7, 6, 8, 9],
      str(ga_nums))
for token in ("構成頂点・代表点規則 | 7 | 12", "cmap Format 4固定値規則 | 6 | 7",
              "schrage算定サイズ是正 | 8 | 14",
              "共有ヘルパ全件サイズ・深度・ピーク是正 | 9 | 15"):
    check(f"J02 GA mapping row: {token.split(' |')[0]}", token in sec1)

rc64 = spec.split("- **7.0.0-rc64**:")[1] if "- **7.0.0-rc64**:" in spec else ""
spec_nums = [int(x) for x in re.findall(r"^    (\d+)\. \*\*", rc64, re.M)]
check("J02 spec changelog rc64 number sequence",
      spec_nums == [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 6],
      str(spec_nums))
for token in ("本履歴7（cmap固定値）＝GA§1の6",
              "本履歴12（構成頂点・代表点）＝GA§1の7",
              "本履歴14（schrage）＝GA§1の8",
              "本履歴15（共有ヘルパ全件）＝GA§1の9",
              "本履歴16（cast算定行）はGA§3-2",
              "番号だけで引用せず、内容名を併記"):
    check(f"J02 spec mapping note: {token[:24]}", token in rc64)

# --- I09: GA section2 rows vs correspondence table rows ---
sec2 = ga.split("## 2.")[1].split("## 3.")[0] if "## 2." in ga and "## 3." in ga else ""
sec2_rows = [r.split("|")[1].strip() for r in sec2.splitlines()
             if r.startswith("| ") and "領域" not in r and "---" not in r]
corr = ga.split("### §2数値と現行キットの対応表")[1] if "### §2数値と現行キットの対応表" in ga else ""
corr_rows = []
for r in corr.splitlines():
    if r.startswith("| ") and "§2の領域" not in r and "---" not in r:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells) == 4:
            corr_rows.append(cells)
check("I09 GA section2 row count", len(sec2_rows) == 24, str(len(sec2_rows)))
check("I09 correspondence row count", len(corr_rows) == 24, str(len(corr_rows)))
check("I09 correspondence regions match section2 in order",
      bool(corr_rows) and [c[0] for c in corr_rows] == sec2_rows,
      "" if [c[0] for c in corr_rows] == sec2_rows else
      f"{[c[0] for c in corr_rows]} vs {sec2_rows}")
check("I09 every row states driver and verdict",
      bool(corr_rows) and all(c[2] and c[3] for c in corr_rows))
verdicts = [c[3] for c in corr_rows]
n_ok = sum(v.startswith("対応あり") for v in verdicts)
n_partial = sum(v.startswith("部分対応") for v in verdicts)
n_missing = len(verdicts) - n_ok - n_partial
print(f"I09 verdict tally: 対応あり={n_ok} 部分対応={n_partial} "
      f"ドライバ欠落/GA数値なし={n_missing} 全{len(verdicts)}行")
check("I09 verdict tally sums to 24", n_ok + n_partial + n_missing == 24)
check("I09 missing/partial honestly kept as FAIL",
      "まではFAILとして残す" in corr and "受け入れハーネス31件の集計へも算入しない" in corr)

# arithmetic behind GA numbers
for name, expr, want in (
        ("helpers 13004=6502x2", 6502 * 2, 13004),
        ("PushConst32 42=21x2", 21 * 2, 42),
        ("Phase2 228=2x2x57", 2 * 2 * 57, 228),
        ("cmap 8068=2017x4", 2017 * 4, 8068),
        ("mini 1200=600x2", 600 * 2, 1200),
        ("geo 8640=144x15x2x2", 144 * 15 * 2 * 2, 8640)):
    check(f"I09 arithmetic {name}", expr == want)

# driver existence / library-only status claimed in the table
for fname in ("fuzzhelpers.py", "helper_size_audit.py", "vtlib.py",
              "pipe_check.py", "cmapspec.py", "gpos_test.py", "comptest.py",
              "fullfont.py", "phase_test.py", "tsdrive.py", "geo_test.py",
              "refparser.py", "test_refparser.py"):
    check(f"I09 driver file exists: {fname}", os.path.exists(os.path.join(KIT, fname)))
for fname in ("fuzzhelpers.py", "cmapspec.py", "comptest.py", "fullfont.py"):
    check(f"I09 library-only (no __main__): {fname}",
          "__main__" not in read(os.path.join(KIT, fname)))
for fname, token in (("fuzzhelpers.py", "random.seed(20261214)"),
                     ("gpos_test.py", "random.seed(20261217)"),
                     ("gpos_test.py", "checked={n}"),
                     ("pipe_check.py", "ppem 8..64"),
                     ("geo_test.py", "compared axis coords"),
                     ("tsdrive.py", "program executions"),
                     ("phase_test.py", "N=600")):
    check(f"I09 token {token} in {fname}", token in read(os.path.join(KIT, fname)))

# --- originals untouched (read-only check against recorded hashes) ---
if os.path.exists(ORIG_HASHES):
    for line in read(ORIG_HASHES).splitlines():
        parts = line.split()
        if len(parts) == 2 and os.path.exists(parts[1]):
            check(f"original unchanged: {os.path.basename(parts[1])}",
                  sha256(parts[1]) == parts[0])

print(f"RESULT: {count - len(fails)}/{count} checks PASS, {len(fails)} FAIL"
      " (not counted into acceptance 31; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
