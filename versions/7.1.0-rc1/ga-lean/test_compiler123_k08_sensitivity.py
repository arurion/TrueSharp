"""K08 compiler123: two sensitivity items adjudicated.

(1) may/should direction convention: live may11 x live must325
    = 3,575 and live should5 x live must325 = 1,625, total
    5,200 pairs, previously not treated as opposing
    (compiler103-108 adjudicated may/should x mustNot only).
    Here the must direction is enumerated and adjudicated
    as if opposing: a conflict would require the must clause
    to require the negation of, or an action incompatible
    with, the permitted/recommended action.
(2) Classification alternative reading named in
    compiler122-k08-undecidable: plain idx4 (explanation)
    read as composite duty (prohibitive 排し + affirmative
    採用する) x must325+mustNot180 = 505, and plain idx317
    (definition) read as affirmative duty x mustNot180.
    Total alternative-reading pairs 685.

Grand total adjudicated here: 5,885 pairs, C0/T0/D5,885/H0
within this scope only (COMP/PRIO named below, rest DIFF).
This does NOT prove absence of obligation contradictions:
population-definition sensitivity (される 608 / 含有 860),
definition-exclusion sensitivity (definition 133 as duty is
99,720-pair scale; act-leaning clusters several thousand),
and Lean compilation remain.  No GA/freeze/completion
claim; serif TH067 not relaxed; spec text unchanged.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("3ac8cdc062100101949b887619a27c270ea21a49"
               "70867801781ceb60d774245c")

# live may/should clause idx -> anchor substring
MAY = {
    53: "クランプを省略してよい",
    131: "高速化してよい",
    431: "処理を継続してよい",
    443: "再構築してよい",
    452: "受理してよい",
    453: "TH073` としてよい",
    454: "診断へ添付してよい",
    455: "既存命令を除去してよい",
    474: "STORAGE_HOST_TIME` として使用してよい",
    476: "再配置してよい",
    487: "indexToLocFormat` は出力サイズに応じて選択してよい",
}
SHOULD = {
    136: "明示指定へ誘導すべき",
    154: "明示指定への誘導を含めるべき",
    296: "診断で誘導すべき",
    375: "ヒントを付与するよう誘導すべき",
    512: "明示指定への誘導を含めるべき",
}
EXPECTED_SHARED = {  # token-sharing vs live must325
    53: 134, 131: 145, 431: 127, 443: 9, 452: 148,
    453: 28, 454: 185, 455: 151, 474: 157, 476: 131,
    487: 46, 136: 123, 154: 92, 296: 172, 375: 82,
    512: 92,
}

# Adjudication groups (all D).  COMP = complementary sides
# of one mechanism / same-direction requirement; PRIO =
# explicit condition, opt-in, scope or priority carve-out
# resolves the overlap; every other pair is DIFF (the must
# clause requires a different action/object/condition and
# does not require negating the permitted/recommended act).
# Near candidates (same section, same TH code, subject
# keywords, preservation/exclusion/negation verbs) were
# read; see reports/compiler123-k08.md.
COMP = {
    53: [49, 54],
    131: [88, 89, 90, 91, 93, 100, 117, 118, 120, 125,
          132, 133, 137, 144, 146, 148, 151, 160, 161,
          509, 510],
    431: [483, 484],
    443: [442, 483, 484],
    452: [446],
    453: [448, 449],
    454: [448, 449],
    455: [421, 448, 449, 456],
    474: [345],
    476: [345, 477, 478],
    487: [483, 484],
    136: [120, 148, 510],
    154: [120, 148, 510],
    296: [297],
    375: [374],
    512: [120, 148, 510],
}
PRIO = {
    53: [51, 52],
    131: [3],
    431: [78, 440, 441, 513],
    443: [446],
    452: [448, 449],
    453: [446],
    454: [3],
    455: [446],
    474: [475],
    476: [475],
    487: [3],
    136: [132],
    154: [3],
    296: [71, 499],
    375: [397, 499],
    512: [3],
}
C_PAIRS, T_PAIRS, H_PAIRS = [], [], []

# Alternative reading: plain idx -> (line, section, anchor,
# directions).  idx4 composite (both directions), idx317
# affirmative (mustNot only).
ALT = {
    4: (24, "1.1", "頂点番号のハードコードを排し",
        ("must", "mustNot")),
    317: (1139, "5.5.1", "対象範囲を確定するものであり",
          ("mustNot",)),
}
ALT_SHARED = {(4, "must"): 4, (4, "mustNot"): 2,
              (317, "mustNot"): 27}
ALT_COMP = {
    (4, "must"): [100, 132, 148, 160, 161, 509, 510],
    (4, "mustNot"): [121, 138, 447],
    (317, "mustNot"): [333, 337, 339, 343, 344],
}
ALT_PRIO = {
    (4, "must"): [35, 36, 69, 201, 209, 214, 216, 268,
                  374, 499],
    (4, "mustNot"): [34, 126, 170, 267, 304, 372, 382,
                     383, 413],
    (317, "mustNot"): [227, 486],
}


def population(spec):
    cur, fence, cand = None, False, []
    for i, line in enumerate(spec.splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = ex.HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur = m.group(2)
            continue
        for seg in ex.segments(line):
            if cur == "1.2" or ex.markers_in(seg):
                continue
            if any(p.search(seg)
                   for _n, p in ex.AMB_MARKERS):
                continue
            if seg.strip().rstrip("。").endswith("する"):
                cand.append((i, cur, seg.strip()))
    return cand


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() \
        == SPEC_SHA256
    _ch, _secs, clauses = ex.extract(spec)
    live = lambda c: not c["mention"] and not c["historical"]  # noqa: E731
    by_mod = {}
    for mod in ("must", "mustNot", "may", "should",
                "shouldNot"):
        by_mod[mod] = [i for i, c in enumerate(clauses)
                       if live(c) and c["modality"] == mod]
    assert len(clauses) == 527
    assert [len(by_mod[m]) for m in
            ("must", "mustNot", "may", "should",
             "shouldNot")] == [325, 180, 11, 5, 0]
    assert by_mod["may"] == sorted(MAY)
    assert by_mod["should"] == sorted(SHOULD)
    for idx, anchor in {**MAY, **SHOULD}.items():
        assert anchor in clauses[idx]["segment"], idx
    checks += 1

    # 2: may/should x must pair set, sharing counts.
    pairs = [(s, j) for s in sorted({**MAY, **SHOULD})
             for j in by_mod["must"]]
    assert len(pairs) == 5200 == 11 * 325 + 5 * 325
    assert len(set(pairs)) == 5200
    for s in sorted({**MAY, **SHOULD}):
        shared = sum(
            1 for j in by_mod["must"]
            if not ex.shares_no_token(clauses[s], clauses[j]))
        assert shared == EXPECTED_SHARED[s], (s, shared)
    checks += 1

    # 3: adjudication groups partition the 5,200, all D.
    pset = set(pairs)
    named = {}
    for name, data in (("COMP", COMP), ("PRIO", PRIO)):
        lst = [(s, j) for s, js in data.items() for j in js]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= pset, name
        named[name] = set(lst)
    assert not (named["COMP"] & named["PRIO"])
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    groups = collections.Counter(
        "COMP" if p in named["COMP"]
        else "PRIO" if p in named["PRIO"] else "DIFF"
        for p in pairs)
    assert sum(groups.values()) == 5200
    checks += 1

    # 4: alternative-reading segments and pair set.
    cand = population(spec)
    assert len(cand) == 554
    alt_pairs = []
    for idx, (line, sec, anchor, dirs) in ALT.items():
        assert cand[idx][0] == line and cand[idx][1] == sec
        assert anchor in cand[idx][2]
        seg = cand[idx][2]
        prow = {"surface_tokens": ex.surface_tokens(seg),
                "obj_tokens": ex.object_tokens(seg),
                "th_emit": set(ex.th_roles(seg)[0])}
        for mod in dirs:
            shared = sum(
                1 for j in by_mod[mod]
                if not ex.shares_no_token(prow, clauses[j]))
            assert shared == ALT_SHARED[(idx, mod)], \
                (idx, mod, shared)
            alt_pairs += [(idx, mod, j) for j in by_mod[mod]]
    assert len(alt_pairs) == 685 == 505 + 180
    assert len(set(alt_pairs)) == 685
    checks += 1

    # 5: alternative-reading groups partition the 685, all D.
    aset = set(alt_pairs)
    anamed = {}
    for name, data in (("COMP", ALT_COMP),
                       ("PRIO", ALT_PRIO)):
        lst = [(i, m, j) for (i, m), js in data.items()
               for j in js]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= aset, name
        anamed[name] = set(lst)
    assert not (anamed["COMP"] & anamed["PRIO"])
    agroups = collections.Counter(
        "COMP" if p in anamed["COMP"]
        else "PRIO" if p in anamed["PRIO"] else "DIFF"
        for p in alt_pairs)
    assert sum(agroups.values()) == 685
    checks += 1

    # 6: negative controls -- a named pair outside the
    # enumerated set, or a dropped source, must be caught
    # by the subset / total assertions above.
    bad = set(named["COMP"]) | {(53, 53)}
    assert not bad <= pset
    assert (len(by_mod["may"]) - 1) * 325 \
        + len(by_mod["should"]) * 325 != 5200
    bad_alt = set(anamed["COMP"]) | {(317, "must", 3)}
    assert not bad_alt <= aset
    checks += 1

    print(f"PASS {checks} checks: may11xmust325 + "
          f"should5xmust325 = 5200 pairs, groups "
          f"{dict(groups)}; alt-reading idx4 composite505 "
          f"+ idx317 affirmative180 = 685 pairs, groups "
          f"{dict(agroups)}; total 5885, "
          f"C0/T0/D5885/H0 in scope only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
