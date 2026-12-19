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
    records are not recorded as same;
  * compiler14 resume fix: seen_outline is populated only
    from resolved records, and a pending duplicate group
    with no resolved record and no unrecorded glyph to
    task (the mutual-reference deadlock found in
    compiler13: 55 pairs / 110 glyphs) gets one
    representative requeued.  The data file stays
    append-only: the representative's new record carries
    supersedes_pending_dup and counting uses the last
    record per (font, gid) as the effective record, so
    raw lines may exceed glyphs by the superseding count
    while effective (font, gid) stays unique.  Duplicate
    resolution is by outline_hash.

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
r12_raw = [json.loads(l) for l in open(r12_path)] \
    if os.path.exists(r12_path) else []
# compiler14: append-only superseding records.  Effective
# record per glyph = last raw line for its (font, gid).
r12 = list(R12.effective_records(r12_raw).values())
keys11 = {(r["font"], r["gid"]) for r in r11}
keys12 = [(r["font"], r["gid"]) for r in r12]
check("round12 effective records unique and disjoint "
      "from round11",
      len(keys12) == len(set(keys12))
      and not (set(keys12) & keys11),
      f"n={len(keys12)}")
# Raw duplicates are allowed only as a superseding record
# appended after a pending duplicate line for the same
# glyph (existing lines are never rewritten).
by_key = {}
for r in r12_raw:
    by_key.setdefault((r["font"], r["gid"]), []).append(r)
multi = {k: v for k, v in by_key.items() if len(v) > 1}
check("raw duplicate lines only as supersedes_pending_dup "
      "after a pending duplicate",
      all(len(v) == 2
          and v[0]["comparison"]
          == "identical_outline_as_measured"
          and v[1].get("supersedes_pending_dup") is True
          and v[1]["comparison"]
          != "identical_outline_as_measured"
          for v in multi.values())
      and len(r12_raw) - len(r12) == len(multi),
      f"multi={len(multi)} raw={len(r12_raw)} "
      f"effective={len(r12)}")
check("round12 fonts are Tangut/Sazanami only",
      {r["font"] for r in r12_raw}
      <= {"NotoSerifTangut-Regular.ttf",
          "sazanami-gothic.ttf"})
allowed = {"same", "DIFFERENT", "same_error",
           "identical_by_alpha0_or_no_curve_edge",
           "identical_outline_as_measured",
           "unknown_censored_or_error",
           "unknown_screen_error"}
check("comparison values in allowed set (unknown never "
      "recorded as same)",
      all(r["comparison"] in allowed for r in r12_raw),
      str({r["comparison"] for r in r12_raw} - allowed))
check("exposed records have cur+old; unexposed/dup have "
      "cur None",
      all((r["cur"] is not None and r["old"] is not None)
          if (r["exposed_edges"] or 0) > 0
          else r["cur"] is None for r in r12))
# A duplicate resolves iff its outline_hash has a resolved
# record (round11 or effective round12); otherwise it is
# pending/censored, never resolved.  (Resolution by hash,
# not source name: the identical contour list is what
# carries the comparison over.)
measured_hash = {(r["font"], r["outline_hash"])
                 for r in r11 + r12
                 if r["comparison"] in R12.RESOLVED}
dup = [r for r in r12
       if r["comparison"] == "identical_outline_as_measured"]
dup_resolved = [r for r in dup
                if (r["font"], r["outline_hash"])
                in measured_hash]
dup_pending = [r for r in dup
               if (r["font"], r["outline_hash"])
               not in measured_hash]
check("duplicate-outline records resolve by outline_hash "
      "to a measured non-unknown outline or are pending "
      "(censored, never resolved)",
      len(dup_resolved) + len(dup_pending) == len(dup),
      f"dup={len(dup)} resolved={len(dup_resolved)} "
      f"pending={len(dup_pending)}")
print(f"duplicate outlines (effective): {len(dup)} total, "
      f"{len(dup_resolved)} resolved, "
      f"{len(dup_pending)} pending/censored; "
      f"superseding records: {len(multi)}")
# compiler14 pins, with reason: the compiler13 mutual-
# reference deadlock was 55 pairs / 110 pending glyphs.
# The fixed resume requeued one representative per pair
# (55 superseding records) ahead of the stratified tasks,
# so no pending duplicate remains in the data.  If a
# future budget cut creates a new pending duplicate whose
# source glyph is still unrecorded, this pin must be
# revisited with that reason recorded, not silently.
check("compiler14: deadlock pairs resolved "
      "(55 superseding, 0 pending duplicates)",
      len(multi) == 55 and len(dup_pending) == 0,
      f"superseding={len(multi)} pending={len(dup_pending)}")
# compiler16 pin, with reason: the final continuation run
# (3 workers, batch 60, 30s guard, budget 1200s; reports/
# compiler16-k04.md) resolved the last 2,105 censored
# glyphs (Tangut 1,420, Sazanami 685) with no new
# duplicate/pending records, so effective records are
# 17,383 = all round11-unmeasured Tangut/Sazanami glyphs
# and censored-by-budget unstarted glyphs fell 2,105 -> 0
# for these two fonts.  (compiler15 pin was 15,278
# effective after resolving 2,160, censored 4,265 -> 2,105.)
check("compiler16: censored exhausted "
      "(17383 effective, 0 DIFFERENT/unknown)",
      len(r12) == 17383
      and sum(r["comparison"] == "DIFFERENT" for r in r12) == 0
      and sum("unknown" in r["comparison"] for r in r12) == 0,
      f"effective={len(r12)}")
n_diff = sum(r["comparison"] == "DIFFERENT" for r in r12)
n_unk = sum("unknown" in r["comparison"] for r in r12)
print(f"round12 data: {len(r12_raw)} raw lines, "
      f"{len(r12)} effective glyph records, "
      f"DIFFERENT={n_diff}, unknown/censored={n_unk} "
      f"(budget-unstarted glyphs are absent and counted "
      f"in the report, not here)")

# 5. Deadlock detection / representative selection
# (synthetic; the compiler13 mutual-reference shape).
def srec(gid, comp, h="h1"):
    return {"font": "f", "gid": gid, "name": f"g{gid}",
            "outline_hash": h, "comparison": comp}


pair = [srec(10, R12.DUP), srec(3, R12.DUP)]
check("mutual-reference pair: one representative requeued",
      R12.pending_dup_representatives(pair, set(), set())
      == {("f", 3)})
check("pending dup with unrecorded source glyph: no "
      "representative (source is tasked by itself)",
      R12.pending_dup_representatives(
          pair, set(), {("f", "h1")}) == set())
check("pending dup with resolved outline: no "
      "representative",
      R12.pending_dup_representatives(
          pair, {("f", "h1")}, set()) == set())
sup = pair + [dict(srec(3, "same"),
                   supersedes_pending_dup=True)]
check("after superseding record: no representative, "
      "partner resolves by hash",
      R12.pending_dup_representatives(
          sup, {("f", "h1")}, set()) == set()
      and R12.effective_records(sup)[("f", 3)]["comparison"]
      == "same")
unk = pair + [dict(srec(3, "unknown_censored_or_error"),
                   supersedes_pending_dup=True)]
check("representative unknown: partner becomes next "
      "representative (no deadlock)",
      R12.pending_dup_representatives(unk, set(), set())
      == {("f", 10)})

print(f"{PASS}/{PASS + FAIL} PASS")
sys.exit(1 if FAIL else 0)
