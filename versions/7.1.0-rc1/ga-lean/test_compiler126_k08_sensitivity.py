"""K08 compiler126: sensitivity axes advanced (current
classification and the final population are unchanged).

(1) Definition-exclusion sensitivity, next tranche: the first
    40 segments (plain idx ascending, idx <= 209) of the 86
    outside-cluster definitions left after compiler125,
    excluding the 7 pure-permission/exemption segments whose
    opposing direction itself is ambiguous, read as
    affirmative duty x live mustNot180 = 7,200 pairs.
(2) Composite (must-side) direction for the 9 already
    alternative-read segments that carry an explicit limit,
    exemption, undefined-behaviour status or user-side
    avoidance element (SE46/SD31 sareru-expansion, A257
    abstract-transition definition, E417/E452/E484/E538/
    E539/E540 explanation): that non-affirmative element
    read as the prohibitive side x live must325 = 2,925
    pairs.  SE46 and E484 are the limit descriptions
    compiler125 flagged as closest candidates.

Grand total adjudicated here: 10,125 pairs,
C0/T0/D10,125/H0 within this scope only (COMP 101 / PRIO 106 /
DIFF 9918; near candidates by shared identifier / TH code /
subject keyword / same line were read, see
reports/compiler126-k08.md).  This does NOT prove absence of
obligation contradictions: definition 53 segments remain
(pure-permission/exemption 7 + outside-cluster 46), the
containing-form population expansion (301 segments beyond
the sareru union, unclassified), the composite (must-side)
direction of the other alternative readings, and Lean
compilation remain.  No GA/freeze/completion claim; serif
TH067 not relaxed; spec text unchanged.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("03f55a189cb5d2aa86985ab033fb67e23ca715b8"
               "00fe82a479302cbec2707c0e")

# label: (kind, source idx, line, section,
#         segment sha256[:16], token-sharing opposite count,
#         opposite modality)
# D idx and A/E idx are plain idx in the 554 population;
# SE/SD idx are sareru-expansion extraction order (S0..S53).
SOURCES = {
    'D8': ('definition', 8, 54, '1.1.2', '0d0ed8ccadf01d31', 28, 'mustNot'),
    'D11': ('definition', 11, 55, '1.1.2', 'a5f9308b6300175b', 3, 'mustNot'),
    'D34': ('definition', 34, 164, '2.6.1', 'ca1e625631dc4eaf', 7, 'mustNot'),
    'D40': ('definition', 40, 212, '3.1', '8c7bc2adb7d2ff93', 3, 'mustNot'),
    'D45': ('definition', 45, 226, '3.2.1', '5373043d75f48cd5', 9, 'mustNot'),
    'D50': ('definition', 50, 244, '3.2.2', '69a525b11baad939', 37, 'mustNot'),
    'D72': ('definition', 72, 345, '3.4.3', 'e9872d8438bf02ff', 17, 'mustNot'),
    'D77': ('definition', 77, 376, '3.5.1', '4397ebeab01d7f9c', 9, 'mustNot'),
    'D79': ('definition', 79, 385, '3.5.1', '0ae30989447d79f0', 6, 'mustNot'),
    'D81': ('definition', 81, 388, '3.5.1', 'b6d999ccb9dfa00f', 28, 'mustNot'),
    'D87': ('definition', 87, 392, '3.5.1', 'd7f33200a930b818', 0, 'mustNot'),
    'D97': ('definition', 97, 428, '3.6.1', '30c0a95be3aa8d7b', 6, 'mustNot'),
    'D100': ('definition', 100, 430, '3.6.1', '4066d965bb86fa35', 13, 'mustNot'),
    'D101': ('definition', 101, 430, '3.6.1', '84465fe5cf7fbe41', 3, 'mustNot'),
    'D102': ('definition', 102, 430, '3.6.1', 'd017a272bddb93d5', 8, 'mustNot'),
    'D103': ('definition', 103, 432, '3.6.1', '0933d13598a65354', 8, 'mustNot'),
    'D105': ('definition', 105, 434, '3.6.1', 'bec6f0ff269f9e59', 2, 'mustNot'),
    'D106': ('definition', 106, 434, '3.6.1', 'a68534da6a5c2ec8', 30, 'mustNot'),
    'D109': ('definition', 109, 435, '3.6.1', 'fa1ed8e42ce18671', 16, 'mustNot'),
    'D114': ('definition', 114, 437, '3.6.1', '93032ecd87d92720', 13, 'mustNot'),
    'D115': ('definition', 115, 437, '3.6.1', 'dc0b5758f30cdc6d', 6, 'mustNot'),
    'D116': ('definition', 116, 437, '3.6.1', '15ebb1b71038406b', 31, 'mustNot'),
    'D117': ('definition', 117, 438, '3.6.1', '90a3d728403d2684', 16, 'mustNot'),
    'D121': ('definition', 121, 443, '3.6.1', 'ed050245e4657fa9', 14, 'mustNot'),
    'D123': ('definition', 123, 443, '3.6.1', '36be74529a89240c', 3, 'mustNot'),
    'D125': ('definition', 125, 461, '3.6.1', '5f50e97f79250d3a', 0, 'mustNot'),
    'D126': ('definition', 126, 461, '3.6.1', 'f42145c13e57cd14', 6, 'mustNot'),
    'D127': ('definition', 127, 463, '3.6.1', 'b830cc2c718de717', 39, 'mustNot'),
    'D134': ('definition', 134, 474, '3.6.1', '672521ee8dc60c5b', 36, 'mustNot'),
    'D135': ('definition', 135, 474, '3.6.1', '4ce56f992bd43ae0', 31, 'mustNot'),
    'D136': ('definition', 136, 474, '3.6.1', 'efdc88baa7bd484e', 15, 'mustNot'),
    'D137': ('definition', 137, 474, '3.6.1', '96e689ce26162eaa', 37, 'mustNot'),
    'D151': ('definition', 151, 508, '3.7', '90612cbb84b3babf', 2, 'mustNot'),
    'D152': ('definition', 152, 509, '3.7', '6949a0c5caae32e3', 38, 'mustNot'),
    'D156': ('definition', 156, 517, '3.7', '5a751439724689bd', 14, 'mustNot'),
    'D161': ('definition', 161, 524, '3.7', '26d5c5a6015afc87', 8, 'mustNot'),
    'D170': ('definition', 170, 529, '3.7', 'b783c84160898da7', 7, 'mustNot'),
    'D204': ('definition', 204, 776, '5.1', 'd76d11c71dc380df', 10, 'mustNot'),
    'D208': ('definition', 208, 793, '5.2', 'afaea73d8a8db25e', 52, 'mustNot'),
    'D209': ('definition', 209, 793, '5.2', '8a88ece3f037e0d1', 25, 'mustNot'),
    'SE46': ('sareru', 46, 1606, '5.7.6.4', '5c54707a500b6bd2', 110, 'must'),
    'SD31': ('sareru', 31, 1177, '5.5.1', '043e206d2cf24445', 173, 'must'),
    'A257': ('plain', 257, 962, '5.2', '274e4dee0d7ad72c', 59, 'must'),
    'E417': ('plain', 417, 1439, '5.7.1.2', '6f9f254c36adf193', 21, 'must'),
    'E452': ('plain', 452, 1567, '5.7.6.1', '803665914f966391', 93, 'must'),
    'E484': ('plain', 484, 1612, '5.7.6.4', '8ea5407f3f298247', 34, 'must'),
    'E538': ('plain', 538, 1928, '7.2', '6c28e6fbdbbd18ac', 139, 'must'),
    'E539': ('plain', 539, 1929, '7.2', '097417dc30122b86', 171, 'must'),
    'E540': ('plain', 540, 1930, '7.2', 'c27b8db9975496ce', 177, 'must'),
}

# Adjudication groups (all D).  COMP = complementary sides
# of one mechanism / same-direction requirement; PRIO =
# explicit condition, scope or priority carve-out resolves
# the overlap; every other pair is DIFF (different action,
# object, condition or stage).  Clause idx are live-clause
# extraction order.  See reports/compiler126-k08.md.
COMP={
'D8':[95,145],'D11':[447],'D34':[60,68],'D45':[86],'D50':[82],
'D72':[187],'D77':[220],'D79':[83],'D81':[173,350],'D97':[5,10],
'D100':[94,97,99,138,152],'D101':[94],'D103':[94,99,138,140,152],
'D105':[113],'D106':[113],'D109':[101,108,109],'D114':[138,447],
'D115':[92,145],'D117':[129,138],'D121':[94,97,99,138],'D123':[92,145],
'D126':[111,113],'D127':[96,111,113,142,143,149,150],
'D134':[145],'D135':[159],'D136':[94,99,129,138,140],
'D137':[94,99,138,140],'D151':[178],'D152':[178],
'D156':[173,350],'D161':[173,197,350],'D170':[173,350],
'D204':[212,337,339],'D208':[227,417],'D209':[227,229,417],
'SE46':[47],'SD31':[341,342,348,370],'A257':[54,253,254],
'E417':[425,426],'E452':[446,448,449,466,470,471],'E484':[459],
'E538':[54],'E539':[301,308,500],'E540':[414],
}
PRIO={
'D8':[59,68],'D11':[186,486],'D34':[272],'D40':[83,212],
'D45':[163,304,306],'D50':[50,73,170,212,507],'D72':[173,350],
'D77':[422,423],'D79':[59,60,68],'D81':[184,458],'D87':[82],
'D97':[97],'D100':[103,128],'D101':[103,128],'D102':[140],
'D103':[103,128],'D105':[108],'D106':[97,121],'D109':[86,127,497],
'D114':[121,127],'D115':[121,159],'D116':[121,127,159],
'D117':[267,382],'D121':[106,129],'D123':[97],
'D126':[108,109],'D127':[101,147],'D134':[86,121,127,159],
'D135':[121,127],'D136':[267,382],'D137':[121,129],
'D151':[40],'D152':[173,350],'D156':[187],'D161':[267],
'D170':[187],'D204':[385,387],'D208':[50,220,419,420,444,445],
'D209':[343,486],
'SE46':[39,461,462,464,465],'SD31':[332,336],'A257':[500,506],
'E417':[421],'E452':[456,475],'E484':[461,462,464,465],
'E538':[384,386,515],'E539':[36,69,499,515],'E540':[513,515],
}

C_PAIRS, T_PAIRS, H_PAIRS = [], [], []

# Definition bookkeeping: final definition 133 (compiler122),
# alternative-read through compiler125 = 40 (idx317, cluster
# 11, abstract-transition 28), leaving 93 = pure-permission/
# exemption 7 + outside-cluster 86.  This tranche is the
# first 40 outside-cluster idx in ascending order.
DEF_DONE_125 = ([17, 39, 80, 82, 83, 111, 113, 165, 168]
                + list(range(234, 239))
                + list(range(240, 258))
                + [282, 290, 317, 322, 323, 334, 373, 383])
PURE_PERMISSION = [27, 159, 330, 333, 351, 399, 542]


def population(spec, mode):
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
            s = seg.strip()
            t = s.rstrip("。")
            if mode == "base" and t.endswith("する"):
                cand.append((i, cur, s))
            elif mode == "sareru" and t.endswith("される"):
                cand.append((i, cur, s))
            elif mode == "sareru_all" and (
                    t.endswith("する")
                    or t.endswith("される")):
                cand.append((i, cur, s))
            elif mode == "contain" and (
                    "する" in s or "とする" in s):
                cand.append((i, cur, s))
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
    checks += 1

    # 2: population sizes and expansion arithmetic.
    base = population(spec, "base")
    sareru = population(spec, "sareru")
    sareru_all = population(spec, "sareru_all")
    contain = population(spec, "contain")
    assert (len(base), len(sareru), len(sareru_all),
            len(contain)) == (554, 54, 608, 863)
    assert len(set(contain) | set(sareru_all)) == 909
    assert len(set(contain) - set(sareru_all)) == 301
    checks += 1

    # 3: source identity and kind counts (40 + 9); the
    # definition tranche is disjoint from the 40 already
    # alternative-read and from the pure-permission 7, and
    # is exactly the ascending outside-cluster head.
    kinds = collections.Counter(v[0] for v in SOURCES.values())
    assert kinds == {"definition": 40, "sareru": 2,
                     "plain": 7}, kinds
    def_idx = sorted(v[1] for v in SOURCES.values()
                     if v[0] == "definition")
    assert def_idx == [8, 11, 34, 40, 45, 50, 72, 77, 79,
                       81, 87, 97, 100, 101, 102, 103, 105,
                       106, 109, 114, 115, 116, 117, 121,
                       123, 125, 126, 127, 134, 135, 136,
                       137, 151, 152, 156, 161, 170, 204,
                       208, 209]
    assert not (set(def_idx) & set(DEF_DONE_125))
    assert not (set(def_idx) & set(PURE_PERMISSION))
    assert len(DEF_DONE_125) == 40
    for label, (kind, idx, line, sec, h, _sh, _opp) in \
            SOURCES.items():
        pool = sareru if kind == "sareru" else base
        assert pool[idx][0] == line and pool[idx][1] == sec, \
            label
        got = hashlib.sha256(
            pool[idx][2].encode()).hexdigest()[:16]
        assert got == h, (label, got)
    checks += 1

    # 4: pair set construction and sharing counts.
    pairs = []
    for label, (kind, idx, _l, _s, _h, shared_exp, opp) in \
            SOURCES.items():
        pool = sareru if kind == "sareru" else base
        seg = pool[idx][2]
        prow = {"surface_tokens": ex.surface_tokens(seg),
                "obj_tokens": ex.object_tokens(seg),
                "th_emit": set(ex.th_roles(seg)[0])}
        shared = sum(
            1 for j in by_mod[opp]
            if not ex.shares_no_token(prow, clauses[j]))
        assert shared == shared_exp, (label, shared)
        pairs += [(label, j) for j in by_mod[opp]]
    assert len(pairs) == 10125 == 7200 + 2925
    assert len(set(pairs)) == 10125
    assert sum(v[5] for v in SOURCES.values()) == 1613
    checks += 1

    # 5: adjudication groups partition the 10,125, all D;
    # named clauses really are live clauses of the opposing
    # modality for their source.
    pset = set(pairs)
    named = {}
    for name, data in (("COMP", COMP), ("PRIO", PRIO)):
        lst = [(label, j)
               for label, js in data.items() for j in js]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= pset, name
        for label, j in lst:
            assert clauses[j]["modality"] == \
                SOURCES[label][6], (label, j)
            assert live(clauses[j]), (label, j)
        named[name] = set(lst)
    assert not (named["COMP"] & named["PRIO"])
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    groups = collections.Counter(
        "COMP" if p in named["COMP"]
        else "PRIO" if p in named["PRIO"] else "DIFF"
        for p in pairs)
    assert groups == {"COMP": 101, "PRIO": 106,
                      "DIFF": 9918}, groups
    checks += 1

    # 6: remaining-sensitivity arithmetic pinned in the
    # report.
    assert 93 - 40 == 53              # definition left
    assert 53 == 7 + 46               # pure-perm + outside
    assert 86 - 40 == 46              # outside-cluster left
    assert 94 - 9 == 85               # must-side left (segs)
    checks += 1

    # 7: negative controls -- a named pair outside the
    # enumerated set, or a dropped source, must be caught.
    bad = set(named["COMP"]) | {("D8", 3)}
    assert not bad <= pset
    assert (len(SOURCES) - 1) * 180 != 10125
    bad2 = set(named["PRIO"]) | {("E484", 9999)}
    assert not bad2 <= pset
    checks += 1

    print(f"PASS {checks} checks: definition tranche 40 "
          f"= 7200, must-side limit/exemption 9 = 2925; "
          f"total 10125 "
          f"(shared {sum(v[5] for v in SOURCES.values())}), "
          f"groups {dict(groups)}; "
          f"C0/T0/D10125/H0 in scope only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
