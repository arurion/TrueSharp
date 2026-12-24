"""K08 compiler122 system 2: classification-boundary unification.

Reproduces the compiler96 plain marker-less population (554
segments) and the live clause counts, applies the unified
boundary rule of reports/compiler122-k08-boundary.md to the
compiler96 classification (duty 380 = affirmative 357 /
prohibitive 20 / composite 3, definition 139, explanation 29,
undecidable 6; pairing 72,275), and pins the resulting
reclassification, the enumerated delta pairs, and their
adjudication (C0/T0/D all/H0 within the delta only).

Unified counts: duty 387 (affirmative 352 / prohibitive 21 /
composite 14), definition 132, explanation 30, undecidable 5;
pairing 77,255.  Delta plain pairs 4,980 (token-sharing 755),
plus 180 ambiguous-form occurrence pairs (unmarked segment at
spec line 1612, ambPermit occurrence x live mustNot) under the
occurrence unit adopted for marked ambiguous forms in
compiler104.  Total delta adjudicated here: 5,160 pairs,
C0/T0/D5,160/H0 (COMP/PRIO named below, rest DIFF).

This does NOT prove absence of obligation contradictions:
5 undecidable segments, the される/含有 population sensitivity
(608/860), the definition-exclusion convention itself, and
Lean compilation remain.  No GA/freeze/completion claim;
serif TH067 not relaxed; spec text unchanged.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("28899b2e01a4af557832e801734f9737917ffc52"
               "20fbcf28a7b4afb1178e2169")

OLD = {"義務": 380, "定義": 139, "説明": 29, "判定不能": 6}
OLD_POL = {"肯定": 357, "禁止的": 20, "複合": 3}
NEW = {"義務": 387, "定義": 132, "説明": 30, "判定不能": 5}
NEW_POL = {"肯定": 352, "禁止的": 21, "複合": 14}

# idx: (line, section, segment sha256[:16], old, new)
# old/new are (category, polarity); polarity "" if not duty.
FLIPS = {
    # definition -> affirmative duty (act / priority / order /
    # diagnostic-assignment clause inside the segment)
    171: (529, "3.7", "4685c6520ad25dc7",
          ("定義", ""), ("義務", "肯定")),
    183: (541, "3.8", "2e36a213da1c0be8",
          ("定義", ""), ("義務", "肯定")),
    295: (1065, "5.3", "a2d325c8cea1974b",
          ("定義", ""), ("義務", "肯定")),
    337: (1152, "5.5.1", "b044ab070ea04fed",
          ("定義", ""), ("義務", "肯定")),
    # definition -> prohibitive duty (processing-scope limit)
    95: (421, "3.6", "4296c87e0fc0d805",
         ("定義", ""), ("義務", "禁止的")),
    96: (428, "3.6.1", "1fb494adb13ef93a",
         ("定義", ""), ("義務", "禁止的")),
    414: (1423, "5.7.1.1", "ab4ce7dd38c83c5d",
          ("定義", ""), ("義務", "禁止的")),
    # definition -> explanation (intro pointer, no pair delta)
    503: (1666, "5.7.7.4", None,
          ("定義", ""), ("説明", "")),
    # undecidable -> definition (fragment restored by context)
    227: (886, "5.2", None,
          ("判定不能", ""), ("定義", "")),
    # affirmative -> composite (explicit prohibitive /
    # permission act beside the affirmative act)
    75: (347, "3.4.3", "7b63d91c807ace7b",
         ("義務", "肯定"), ("義務", "複合")),
    107: (434, "3.6.1", "fbcbdf782a193a2c",
          ("義務", "肯定"), ("義務", "複合")),
    277: (1019, "5.2.5", "ecaf77f5f3b5f795",
          ("義務", "肯定"), ("義務", "複合")),
    293: (1065, "5.3", "c28e0dd706df6f93",
          ("義務", "肯定"), ("義務", "複合")),
    296: (1065, "5.3", "7ecb8e5b6baaef42",
          ("義務", "肯定"), ("義務", "複合")),
    369: (1260, "5.5.4", "be4407e14f4f7603",
          ("義務", "肯定"), ("義務", "複合")),
    439: (1538, "5.7.5.1", "eff9b23723e12fba",
          ("義務", "肯定"), ("義務", "複合")),
    471: (1606, "5.7.6.4", "5dcd38cdd10a5ed9",
          ("義務", "肯定"), ("義務", "複合")),
    511: (1711, "5.7.10", "33366f806117a78a",
          ("義務", "肯定"), ("義務", "複合")),
    # prohibitive -> composite (affirmative act beside the
    # prohibitive act)
    332: (1150, "5.5.1", "1565a841d4b14d9c",
          ("義務", "禁止的"), ("義務", "複合")),
    466: (1604, "5.7.6.4", "b54ddf3f0c2ba23f",
          ("義務", "禁止的"), ("義務", "複合")),
}

# Delta pair direction per flipped plain idx: the opposite
# modality newly paired.  Category flips pair against their
# full opposite side; polarity flips pair against the side
# not covered before.
DELTA_DIR = {
    171: "mustNot", 183: "mustNot", 295: "mustNot",
    337: "mustNot", 95: "must", 96: "must", 414: "must",
    75: "must", 107: "must", 277: "must", 293: "must",
    296: "must", 369: "must", 439: "must", 471: "must",
    511: "must", 332: "mustNot", 466: "mustNot",
}
EXPECTED_DELTA = 4980
EXPECTED_DELTA_SHARED = 755

# Adjudication groups within the delta (all D).  COMP =
# complementary sides of one mechanism; PRIO = explicit
# priority/exception/scope carve-out resolves the overlap;
# every other delta pair is DIFF (different condition,
# object, stage or action).  Near candidates (token-sharing,
# same-section, subject-keyword) were read; see report.
COMP = {
    171: [80, 81, 180, 182],
    183: [190, 191],
    295: [298, 472, 473],
    337: [339, 357],
    95: [313],
    96: [88, 89, 90, 91, 93, 98, 100, 107, 110, 117, 118,
         122, 125, 132, 161, 509],
    414: [418],
    75: [69, 70, 71, 327],
    107: [88, 89, 90, 91, 98, 100, 107, 117, 118, 122,
          132, 148, 151],
    277: [278, 282, 418],
    293: [71, 216, 303, 324, 374, 397, 499],
    296: [297, 448, 449, 475],
    369: [39],
    439: [437, 442, 446],
    471: [459, 461, 462],
    511: [490, 493],
    332: [333, 337, 339],
    466: [460, 463],
}
PRIO = {
    295: [231],
    75: [324, 325],
    107: [110],
    277: [286],
    471: [464, 465],
}
C_PAIRS, T_PAIRS, H_PAIRS = [], [], []

# Ambiguous-form occurrence delta: unmarked segment at line
# 1612 (priority kind ambProhib, already paired x must in
# the 16,080 universe) also carries ambPermit occurrences
# (証明できる/追跡できる, condition descriptions).  Under
# the compiler104 occurrence unit its permit side pairs
# x live mustNot: 180 pairs, token-sharing 64, all D.
AMB_LINE = 1612
AMB_HASH = "3e6964a81a4406e7"
AMB_COMP = [458, 460, 463]
AMB_PRIO = [55, 80, 81, 212]
EXPECTED_AMB_DELTA = 180
EXPECTED_AMB_SHARED = 64

# Sensitivity clusters kept as definition under the unified
# rule (alternative act-leaning rule would add pairs; see
# report).  Sizes pinned, not adjudicated here.
SENSITIVITY = {
    "abstract_transition": (
        [80, 82, 83, 234, 235, 236, 237, 238]
        + list(range(240, 258)) + [322, 323]),
    "pure_permission_exemption": [27, 159, 330, 333, 351,
                                 399, 542],
    "format_fixed_value": [282, 290, 334],
    "diagnostic_position": [17, 39, 113, 373],
    "accounting": [165, 168, 383],
    "order_key": [111],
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


def apply_flips(old, old_pol, flips):
    new, new_pol = dict(old), dict(old_pol)
    for _idx, (_l, _s, _h, (oc, op), (nc, np_)) in \
            flips.items():
        new[oc] -= 1
        new[nc] += 1
        if op:
            new_pol[op] -= 1
        if np_:
            new_pol[np_] += 1
    return new, new_pol


def pairing(pol, n_must, n_mustnot):
    return (pol["肯定"] * n_mustnot
            + pol["禁止的"] * n_must
            + pol["複合"] * (n_must + n_mustnot))


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() \
        == SPEC_SHA256
    cand = population(spec)
    assert len(cand) == 554
    _ch, secs, clauses = ex.extract(spec)
    live = lambda c: not c["mention"] and not c["historical"]
    must = [i for i, c in enumerate(clauses)
            if live(c) and c["modality"] == "must"]
    mustnot = [i for i, c in enumerate(clauses)
               if live(c) and c["modality"] == "mustNot"]
    may = [i for i, c in enumerate(clauses)
           if live(c) and c["modality"] == "may"]
    should = [i for i, c in enumerate(clauses)
              if live(c) and c["modality"] == "should"]
    shouldnot = [i for i, c in enumerate(clauses)
                 if live(c)
                 and c["modality"] == "shouldNot"]
    assert len(clauses) == 527
    assert (len(must), len(mustnot), len(may),
            len(should), len(shouldnot)) \
        == (325, 180, 11, 5, 0)
    checks += 1

    # 2: flipped segments are the pinned segments; the
    # identical-text pair 337/531 and the 正とする forms
    # 59/88/171 that prove the wobble are present.
    for idx, (line, sec, h, _o, _n) in FLIPS.items():
        assert cand[idx][0] == line, (idx, cand[idx])
        assert cand[idx][1] == sec, (idx, cand[idx])
        if h is not None:
            got = hashlib.sha256(
                cand[idx][2].encode()).hexdigest()[:16]
            assert got == h, (idx, got)
    assert cand[337][2] == cand[531][2]
    for idx in (59, 88, 171):
        assert cand[idx][2].rstrip("。").endswith("を正とする")
    assert cand[227][2] == ")$ とする。"
    checks += 1

    # 3: unified counts and pairing totals.
    new, new_pol = apply_flips(OLD, OLD_POL, FLIPS)
    assert new == NEW, new
    assert new_pol == NEW_POL, new_pol
    assert sum(NEW.values()) == 554
    assert pairing(OLD_POL, 325, 180) == 72275
    assert pairing(NEW_POL, 325, 180) == 77255
    assert 77255 - 72275 == EXPECTED_DELTA
    checks += 1

    # 4: delta pair set construction and sharing count.
    targets = {"must": must, "mustNot": mustnot}
    delta = []
    shared = 0
    for idx, mod in DELTA_DIR.items():
        seg = cand[idx][2]
        prow = {"surface_tokens": ex.surface_tokens(seg),
                "obj_tokens": ex.object_tokens(seg),
                "th_emit": set(ex.th_roles(seg)[0])}
        for ci in targets[mod]:
            delta.append((idx, ci))
            if not ex.shares_no_token(prow, clauses[ci]):
                shared += 1
    assert len(delta) == EXPECTED_DELTA
    assert len(set(delta)) == EXPECTED_DELTA
    assert shared == EXPECTED_DELTA_SHARED, shared
    checks += 1

    # 5: adjudication groups partition the delta, all D.
    dset = set(delta)
    named = {}
    for name, data in (("COMP", COMP), ("PRIO", PRIO)):
        lst = [(i, c) for i, cs in data.items() for c in cs]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= dset, name
        named[name] = set(lst)
    assert not (named["COMP"] & named["PRIO"])
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    groups = collections.Counter()
    for pair in delta:
        if pair in named["COMP"]:
            groups["COMP"] += 1
        elif pair in named["PRIO"]:
            groups["PRIO"] += 1
        else:
            groups["DIFF"] += 1
    assert sum(groups.values()) == EXPECTED_DELTA
    checks += 1

    # 6: ambiguous-form inventory and occurrence delta.
    amb, n_marked, n_mention = ex.extract_ambiguous(spec)
    assert len(amb) == 70 and n_marked == 23
    assert n_mention == 0
    assert collections.Counter(x["amb_name"] for x in amb) \
        == {"ambPermit": 34, "ambProhib": 24,
            "ambShould": 7, "ambDuty": 5}
    # segment-unit universe (compiler22): 16,080
    assert 24 * 325 + (34 + 5 + 7) * 180 == 16080
    seg1612 = [x for x in amb if x["line"] == AMB_LINE
               and "追跡できない" in x["segment"]]
    assert len(seg1612) == 1
    x = seg1612[0]
    assert x["amb_name"] == "ambProhib"
    assert "証明できる" in x["segment"]
    assert "追跡できる" in x["segment"]
    assert hashlib.sha256(
        x["segment"].encode()).hexdigest()[:16] == AMB_HASH
    prow = {"surface_tokens": x["surface_tokens"],
            "obj_tokens": x["obj_tokens"],
            "th_emit": set(x["th_emit"])}
    amb_shared = sum(
        1 for ci in mustnot
        if not ex.shares_no_token(prow, clauses[ci]))
    assert amb_shared == EXPECTED_AMB_SHARED, amb_shared
    assert set(AMB_COMP) | set(AMB_PRIO) <= set(mustnot)
    assert not (set(AMB_COMP) & set(AMB_PRIO))
    checks += 1

    # 7: sensitivity clusters are disjoint from flips and
    # each other; sizes pinned.
    seen = set()
    for name, idxs in SENSITIVITY.items():
        assert not (set(idxs) & set(FLIPS)), name
        assert not (set(idxs) & seen), name
        seen |= set(idxs)
    assert {k: len(v) for k, v in SENSITIVITY.items()} == {
        "abstract_transition": 28,
        "pure_permission_exemption": 7,
        "format_fixed_value": 3,
        "diagnostic_position": 4,
        "accounting": 3,
        "order_key": 1}
    checks += 1

    # 8: negative controls -- dropping or altering a flip
    # must break the unified totals.
    for bad in ({k: v for k, v in FLIPS.items() if k != 337},
                {**FLIPS, 337: FLIPS[337][:3]
                 + (("定義", ""), ("定義", ""))}):
        bn, bp = apply_flips(OLD, OLD_POL, bad)
        assert (bn, bp) != (NEW, NEW_POL)
    checks += 1

    print(f"PASS {checks} checks: population 554, unified "
          f"duty 387 (352/21/14), definition 132, "
          f"explanation 30, undecidable 5; pairing "
          f"72275 -> 77255 (delta {EXPECTED_DELTA}, "
          f"shared {shared}); groups {dict(groups)}; "
          f"amb occurrence delta {EXPECTED_AMB_DELTA} "
          f"(shared {amb_shared}); C0/T0/D"
          f"{EXPECTED_DELTA + EXPECTED_AMB_DELTA}/H0 "
          f"in delta only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
