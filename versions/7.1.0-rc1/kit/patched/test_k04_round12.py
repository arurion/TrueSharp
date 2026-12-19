#!/usr/bin/env python3
"""K04 round12: validity of the Tangut/Sazanami expansion
measurement (reports/round12-k04k08.md).

logs/round12_k04_measure.py differs from round11 in three
ways, and this test pins their premises:

  * screen-first: glyphs with no exposed candidate edge
    (curve_pieces nonempty and secant alpha != 0) are not
    extracted at all; their old/new identity rests on the
    alpha=0/no-curve argument pinned in test_k04_round11.py
    and re-checked here on the round12 work() path;
  * duplicate outlines: a glyph whose expanded contour
    list is identical (sha256) to an already-measured
    same-font glyph carries over that comparison without
    re-extraction; extraction input is the contour list
    only, checked here by running work() twice on the
    round9 flip contours;
  * budget censoring: glyphs never started are absent
    from logs/round12-k04-data.jsonl and must be counted
    unmeasured/censored-by-budget, never unchanged; the
    data-file checks below assert record uniqueness, no
    overlap with round11, and that unknown/censored
    records are not recorded as same.

No GA/completion claim; residual FAILs are in the report.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "..", "..", "logs"))
import extraction as ex  # noqa: E402
import round12_k04_measure as R12  # noqa: E402
from round11_k04_measure import clear  # noqa: E402

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name} {detail}")


def task(contours):
    pts = sum(len(c) for c in contours)
    off = sum(1 for c in contours for q in c if not q[2])
    return ("synthetic", 0, "synth", None, pts, len(contours),
            off, False, contours, 30.0)


# 1. Screen-first: unexposed glyph is not extracted.
rect = [[(0, 0, 1), (100, 0, 1), (100, 200, 1), (0, 200, 1)]]
rec = R12.work(task(rect))
check("unexposed: identical_by_alpha0, cur/old None",
      rec["comparison"]
      == "identical_by_alpha0_or_no_curve_edge"
      and rec["cur"] is None and rec["old"] is None
      and rec["exposed_edges"] == 0, str(rec["comparison"]))

# 2. Exposed flip glyph: both versions extracted, DIFFERENT.
flip = [[(0, 0, 1), (54, 42, 0), (180, -6, 0), (100, 13, 1),
         (100, 15, 1), (130, 15, 1), (130, -300, 1),
         (0, -300, 1)]]
rec1 = R12.work(task(flip))
check("flip: exposed and DIFFERENT (old bars 2, cur 1)",
      rec1["exposed_edges"] > 0
      and rec1["comparison"] == "DIFFERENT"
      and rec1["cur"]["bars"] == 1
      and rec1["old"]["bars"] == 2,
      f"{rec1['comparison']} cur={rec1['cur']} "
      f"old={rec1['old']}")

# 3. Duplicate outline carry-over premise: identical contour
# list gives identical comparison and signature counts.
rec2 = R12.work(task([list(c) for c in flip]))
check("duplicate outline: same hash/comparison/counts",
      rec2["outline_hash"] == rec1["outline_hash"]
      and rec2["comparison"] == rec1["comparison"]
      and rec2["cur"]["stems"] == rec1["cur"]["stems"]
      and rec2["cur"]["bars"] == rec1["cur"]["bars"])
clear(ex)

# 4. Data file integrity (partial/budget-cut data included).
logs = os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "..", "..", "logs")
r11 = [json.loads(l) for l in
       open(os.path.join(logs, "round11-k04-data.jsonl"))]
r12_path = os.path.join(logs, "round12-k04-data.jsonl")
r12 = [json.loads(l) for l in open(r12_path)] \
    if os.path.exists(r12_path) else []
keys11 = {(r["font"], r["gid"]) for r in r11}
keys12 = [(r["font"], r["gid"]) for r in r12]
check("round12 records unique and disjoint from round11",
      len(keys12) == len(set(keys12))
      and not (set(keys12) & keys11),
      f"n={len(keys12)}")
check("round12 fonts are Tangut/Sazanami only",
      {r["font"] for r in r12}
      <= {"NotoSerifTangut-Regular.ttf",
          "sazanami-gothic.ttf"})
allowed = {"same", "DIFFERENT", "same_error",
           "identical_by_alpha0_or_no_curve_edge",
           "identical_outline_as_measured",
           "unknown_censored_or_error",
           "unknown_screen_error"}
check("comparison values in allowed set (unknown never "
      "recorded as same)",
      all(r["comparison"] in allowed for r in r12),
      str({r["comparison"] for r in r12} - allowed))
check("exposed records have cur+old; unexposed/dup have "
      "cur None",
      all((r["cur"] is not None and r["old"] is not None)
          if (r["exposed_edges"] or 0) > 0
          else r["cur"] is None for r in r12))
# A duplicate whose source outline was itself scheduled
# in round12 carries "pending_round12" until that source
# is measured; if the budget cut leaves the source
# unstarted, the duplicate is censored-by-budget too and
# the report must not count it resolved.  Resolve here:
# source measured (round11 or round12, non-unknown) or
# explicitly pending, nothing else.
measured = {(r["font"], r["name"]): r["comparison"]
            for r in r11 + r12
            if r["comparison"]
            != "identical_outline_as_measured"}
dup = [r for r in r12
       if r["comparison"] == "identical_outline_as_measured"]
dup_resolved = [r for r in dup
                if measured.get((r["font"],
                                 r["outline_source"]))
                in allowed - {"unknown_censored_or_error",
                              "unknown_screen_error",
                              "identical_outline_as_measured"}]
dup_pending = [r for r in dup
               if r.get("outline_source_comparison")
               in ("pending_round12",
                   # compiler8 resume: duplicate of a duplicate
                   # whose source outline is itself unmeasured
                   # is censored too, never resolved.
                   "identical_outline_as_measured")
               and r not in dup_resolved]
check("duplicate-outline records resolve to a measured "
      "non-unknown source or are explicitly pending "
      "(censored-by-budget if source unstarted)",
      len(dup_resolved) + len(dup_pending) == len(dup),
      f"dup={len(dup)} resolved={len(dup_resolved)} "
      f"pending={len(dup_pending)}")
print(f"duplicate outlines: {len(dup)} total, "
      f"{len(dup_resolved)} resolved, "
      f"{len(dup_pending)} pending/censored")
n_diff = sum(r["comparison"] == "DIFFERENT" for r in r12)
n_unk = sum("unknown" in r["comparison"] for r in r12)
print(f"round12 data: {len(r12)} records, "
      f"DIFFERENT={n_diff}, unknown/censored={n_unk} "
      f"(budget-unstarted glyphs are absent and counted "
      f"in the report, not here)")

print(f"{PASS}/{PASS + FAIL} PASS")
sys.exit(1 if FAIL else 0)
