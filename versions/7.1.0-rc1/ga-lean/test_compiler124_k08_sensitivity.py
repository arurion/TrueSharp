"""K08 compiler124: three sensitivity axes advanced.

(1) Population-definition sensitivity: the される expansion
    (608 - 554 = 54 new segments, compiler95) is classified
    under the compiler122 unified boundary rule as duty 30
    (affirmative 27 / composite 3) / definition 16 /
    explanation 8.  The duty 30 pair against live mustNot180
    (affirmative) or must325+mustNot180 (composite):
    27*180 + 3*505 = 6,375 pairs, adjudicated here.
(2) Definition-exclusion sensitivity: the act-leaning
    definition clusters of compiler122-boundary other than
    abstract-transition (28) and pure-permission (7) --
    format/fixed-value 3, diagnostic-position 4,
    accounting 3, order-key 1 = 11 segments -- read as
    affirmative duty x live mustNot180 = 1,980 pairs.
(3) Classification alternative reading beyond idx4/317
    (compiler123): duty-leaning explanation segments
    idx124/205/362/406 read as affirmative duty
    x live mustNot180 = 720 pairs.

Grand total adjudicated here: 9,075 pairs,
C0/T0/D9,075/H0 within this scope only (COMP/PRIO named
below, rest DIFF; near candidates by shared identifier /
TH code / subject keyword were read, see
reports/compiler124-k08.md).  This does NOT prove absence
of obligation contradictions: 含有 population expansion
(298 segments beyond the される union, unclassified),
definition 121 and explanation 26 segments not yet read
as duty (including abstract-transition 28 and
pure-permission 7 clusters), the される definition/
explanation 24, and Lean compilation remain.
No GA/freeze/completion claim; serif TH067 not relaxed;
spec text unchanged.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("28899b2e01a4af557832e801734f9737917ffc52"
               "20fbcf28a7b4afb1178e2169")

# される-expansion segments in extraction order:
# k: (line, section, segment sha256[:16], category, polarity)
SARERU = {
    0: (84, "2.2", "60f6515da0a9089f", "definition", ""),
    1: (91, "2.4", "9e7c066986e8b65d", "definition", ""),
    2: (100, "2.5.1", "163182298d576b02", "definition", ""),
    3: (132, "2.6.1", "068ca1a19cf2a3d0", "duty", "affirmative"),
    4: (132, "2.6.1", "0fa1d28d6fbf9583", "duty", "composite"),
    5: (196, "2.7", "e3b0c2ca70dc9600", "definition", ""),
    6: (211, "3.1", "459858e859aafdb1", "definition", ""),
    7: (233, "3.2.1", "4709e70d24f7b366", "duty", "affirmative"),
    8: (295, "3.4", "293f4895f855ef72", "duty", "affirmative"),
    9: (469, "3.6.1", "7edb2e1d4dbd9b04", "duty", "affirmative"),
    10: (504, "3.7", "e5b287692b4b4d49", "definition", ""),
    11: (518, "3.7", "c03e54d65312b25e", "definition", ""),
    12: (537, "3.8", "f77b6920630a9c48", "definition", ""),
    13: (827, "5.2", "07ee919de8cde14f", "definition", ""),
    14: (921, "5.2", "e1c10dece1b1aeeb", "duty", "composite"),
    15: (959, "5.2", "509c115cdad6c569", "duty", "affirmative"),
    16: (967, "5.2.1", "a290241ce47c2005", "duty", "affirmative"),
    17: (971, "5.2.1", "1158c6b204d24520", "duty", "affirmative"),
    18: (975, "5.2.1", "773a14a96a5da7e4", "duty", "affirmative"),
    19: (975, "5.2.1", "47337b4658c1136a", "duty", "affirmative"),
    20: (976, "5.2.1", "beee093a28fa3c0b", "duty", "affirmative"),
    21: (984, "5.2.2", "05ae236cce2c8f46", "definition", ""),
    22: (994, "5.2.3", "5a1e72fdcd3f4ae3", "duty", "affirmative"),
    23: (1089, "5.3", "1d4269e2abe48d1b", "duty", "affirmative"),
    24: (1101, "5.3", "116999a2fec41b8b", "explanation", ""),
    25: (1118, "5.4", "7b1be91fdce2ec30", "duty", "affirmative"),
    26: (1121, "5.4", "797c75a552c740a5", "definition", ""),
    27: (1123, "5.4", "416fc61cc0af0e60", "duty", "affirmative"),
    28: (1132, "5.4", "79c7771f20839c58", "duty", "affirmative"),
    29: (1132, "5.4", "c0aa86e02798ed0e", "duty", "affirmative"),
    30: (1145, "5.5.1", "2b3335f7525e71f7", "duty", "affirmative"),
    31: (1177, "5.5.1", "043e206d2cf24445", "definition", ""),
    32: (1180, "5.5.1", "c8745b74e3634e4c", "duty", "affirmative"),
    33: (1181, "5.5.1", "37378b645ce3958b", "explanation", ""),
    34: (1194, "5.5.2", "39a5d55c7084a2fa", "duty", "affirmative"),
    35: (1197, "5.5.2", "75a150c105d49c48", "duty", "affirmative"),
    36: (1197, "5.5.2", "2c3c5b8bb4edb67c", "definition", ""),
    37: (1248, "5.5.3", "24978faa019ecd39", "explanation", ""),
    38: (1256, "5.5.4", "a6c5a1f4c2e32cde", "explanation", ""),
    39: (1257, "5.5.4", "ee37fb217716ba82", "explanation", ""),
    40: (1303, "5.5.6", "8cfce7e2d58a3d7d", "duty", "affirmative"),
    41: (1335, "5.5.8", "a265b200548ea25b", "duty", "affirmative"),
    42: (1339, "5.5.8", "e16c693385e8dfb3", "duty", "affirmative"),
    43: (1350, "5.6.1", "6220e216caca2a48", "duty", "composite"),
    44: (1355, "5.6.2", "319f8d2f4e79452e", "duty", "affirmative"),
    45: (1376, "5.6.2", "2865c6f260a055ca", "explanation", ""),
    46: (1606, "5.7.6.4", "5c54707a500b6bd2", "explanation", ""),
    47: (1608, "5.7.6.4", "3cc96a8828fa17b5", "duty", "affirmative"),
    48: (1666, "5.7.7.4", "0a54b9f994df3486", "definition", ""),
    49: (1682, "5.7.7.5", "87f6071c802dde33", "duty", "affirmative"),
    50: (1742, "6.2", "4a2c7711e9562d98", "duty", "affirmative"),
    51: (1819, "7.1", "6759df7212079351", "definition", ""),
    52: (2022, "7.3.2", "6ac4f01876e7ea92", "explanation", ""),
    53: (2107, "7.3.5", "acf52104c27bf732", "definition", ""),
}

# Definition-cluster (D) and explanation alternative-reading
# (E) sources, plain idx in the 554 population:
# label: (plain idx, line, section, segment sha256[:16])
DE_SOURCES = {
    "D282": (282, 1026, "5.2.5", "67136b0cb19e040c"),
    "D290": (290, 1063, "5.3", "426146154689c6ff"),
    "D334": (334, 1151, "5.5.1", "03d87313472675ef"),
    "D17": (17, 81, "2.1", "fef8805a97c58387"),
    "D39": (39, 184, "2.6.2", "133049e5e893aa04"),
    "D113": (113, 436, "3.6.1", "f301bece75e9a825"),
    "D373": (373, 1312, "5.5.6", "31fbe6e972f26712"),
    "D165": (165, 525, "3.7", "be028f1129510f58"),
    "D168": (168, 526, "3.7", "5ea43db039e9da65"),
    "D383": (383, 1317, "5.5.7", "c23364f46d9aecca"),
    "D111": (111, 436, "3.6.1", "dd5af6d56ce7c809"),
    "E124": (124, 456, "3.6.1", "c7b4672a336aec26"),
    "E205": (205, 782, "5.1", "6d60b2922e5f4e7b"),
    "E362": (362, 1248, "5.5.3", "45b4d0469056f957"),
    "E406": (406, 1377, "5.6.2", "33ce143cde8eb906"),
}

EXPECTED_SHARED = {  # (label, direction) -> token-sharing
    ("S3", "mustNot"): 0, ("S4", "must"): 49,
    ("S4", "mustNot"): 9, ("S7", "mustNot"): 5,
    ("S8", "mustNot"): 26, ("S9", "mustNot"): 23,
    ("S14", "must"): 103, ("S14", "mustNot"): 31,
    ("S15", "mustNot"): 54, ("S16", "mustNot"): 21,
    ("S17", "mustNot"): 9, ("S18", "mustNot"): 16,
    ("S19", "mustNot"): 43, ("S20", "mustNot"): 9,
    ("S22", "mustNot"): 5, ("S23", "mustNot"): 1,
    ("S25", "mustNot"): 40, ("S27", "mustNot"): 1,
    ("S28", "mustNot"): 38, ("S29", "mustNot"): 1,
    ("S30", "mustNot"): 16, ("S32", "mustNot"): 20,
    ("S34", "mustNot"): 10, ("S35", "mustNot"): 3,
    ("S40", "mustNot"): 35, ("S41", "mustNot"): 0,
    ("S42", "mustNot"): 12, ("S43", "must"): 100,
    ("S43", "mustNot"): 37, ("S44", "mustNot"): 9,
    ("S47", "mustNot"): 4, ("S49", "mustNot"): 2,
    ("S50", "mustNot"): 10, ("D282", "mustNot"): 2,
    ("D290", "mustNot"): 10, ("D334", "mustNot"): 8,
    ("D17", "mustNot"): 8, ("D39", "mustNot"): 0,
    ("D113", "mustNot"): 35, ("D373", "mustNot"): 49,
    ("D165", "mustNot"): 9, ("D168", "mustNot"): 16,
    ("D383", "mustNot"): 31, ("D111", "mustNot"): 30,
    ("E124", "mustNot"): 10, ("E205", "mustNot"): 33,
    ("E362", "mustNot"): 11, ("E406", "mustNot"): 29,
}

# Adjudication groups (all D).  COMP = complementary sides
# of one mechanism / same-direction requirement; PRIO =
# explicit condition, scope or priority carve-out resolves
# the overlap; every other pair is DIFF (different action,
# object, condition or stage).  Clause idx are live-clause
# extraction order.  See reports/compiler124-k08.md.
COMP = {
    ("S4", "must"): [71],
    ("S7", "mustNot"): [59, 68],
    ("S8", "mustNot"): [59, 60],
    ("S9", "mustNot"): [99, 138, 155],
    ("S14", "must"): [192, 239, 360],
    ("S15", "mustNot"): [229, 258],
    ("S16", "mustNot"): [222, 223],
    ("S17", "mustNot"): [59, 68],
    ("S18", "mustNot"): [59, 68],
    ("S19", "mustNot"): [86, 159],
    ("S23", "mustNot"): [87],
    ("S25", "mustNot"): [156],
    ("S27", "mustNot"): [413],
    ("S28", "mustNot"): [330],
    ("S29", "mustNot"): [330],
    ("S30", "mustNot"): [227],
    ("S32", "mustNot"): [227, 472, 473],
    ("S35", "mustNot"): [173, 180, 350],
    ("S42", "mustNot"): [385],
    ("S43", "must"): [54, 395],
    ("S43", "mustNot"): [184, 387],
    ("S44", "mustNot"): [372, 382, 383],
    ("S47", "mustNot"): [138, 463],
    ("S49", "mustNot"): [318],
    ("S50", "mustNot"): [175],
    ("D282", "mustNot"): [284],
    ("D290", "mustNot"): [86, 159, 295, 318],
    ("D334", "mustNot"): [333, 337, 339, 385],
    ("D17", "mustNot"): [357],
    ("D39", "mustNot"): [357],
    ("D113", "mustNot"): [126, 357],
    ("D373", "mustNot"): [156, 357, 422, 423],
    ("D165", "mustNot"): [227, 417],
    ("D168", "mustNot"): [227, 417],
    ("D383", "mustNot"): [337, 339, 385],
    ("D111", "mustNot"): [109, 121, 123, 126, 127, 129],
    ("E124", "mustNot"): [139],
    ("E205", "mustNot"): [178],
    ("E362", "mustNot"): [212, 229],
    ("E406", "mustNot"): [115, 116, 150, 467, 468],
}
PRIO = {
    ("S3", "mustNot"): [240],
    ("S4", "mustNot"): [240],
    ("S7", "mustNot"): [34],
    ("S8", "mustNot"): [460],
    ("S9", "mustNot"): [372],
    ("S14", "must"): [245, 249],
    ("S14", "mustNot"): [458],
    ("S15", "mustNot"): [232],
    ("S16", "mustNot"): [33],
    ("S17", "mustNot"): [34],
    ("S18", "mustNot"): [34],
    ("S19", "mustNot"): [34, 269],
    ("S20", "mustNot"): [34, 330],
    ("S22", "mustNot"): [281, 284],
    ("S23", "mustNot"): [330],
    ("S25", "mustNot"): [304, 372, 382],
    ("S27", "mustNot"): [135],
    ("S28", "mustNot"): [281],
    ("S30", "mustNot"): [344],
    ("S32", "mustNot"): [424],
    ("S34", "mustNot"): [508],
    ("S40", "mustNot"): [376, 382, 383],
    ("S41", "mustNot"): [240],
    ("S42", "mustNot"): [387],
    ("S43", "must"): [49, 51, 52, 384, 386, 390],
    ("S43", "mustNot"): [337, 339],
    ("S44", "mustNot"): [422, 423],
    ("S47", "mustNot"): [494, 495],
    ("S49", "mustNot"): [419, 420],
    ("S50", "mustNot"): [488, 489],
    ("D282", "mustNot"): [281],
    ("D290", "mustNot"): [163, 306],
    ("D334", "mustNot"): [387],
    ("D373", "mustNot"): [382, 383],
    ("D165", "mustNot"): [50],
    ("D168", "mustNot"): [123, 124],
    ("D383", "mustNot"): [387],
    ("D111", "mustNot"): [34],
    ("E124", "mustNot"): [34],
    ("E205", "mustNot"): [212],
    ("E362", "mustNot"): [318],
    ("E406", "mustNot"): [422, 423],
}
C_PAIRS, T_PAIRS, H_PAIRS = [], [], []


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
            len(contain)) == (554, 54, 608, 860)
    assert len(set(contain) | set(sareru_all)) == 906
    assert len(set(contain) - set(sareru_all)) == 298
    assert len(set(contain) - set(base)) == 306
    checks += 1

    # 3: される54 identity and classification counts.
    assert sorted(SARERU) == list(range(54))
    for k, (line, sec, h, _cat, _pol) in SARERU.items():
        assert sareru[k][0] == line and sareru[k][1] == sec
        got = hashlib.sha256(
            sareru[k][2].encode()).hexdigest()[:16]
        assert got == h, (k, got)
    cats = collections.Counter(
        (c, p) for _l, _s, _h, c, p in SARERU.values())
    assert cats == {("duty", "affirmative"): 27,
                    ("duty", "composite"): 3,
                    ("definition", ""): 16,
                    ("explanation", ""): 8}, cats
    checks += 1

    # 4: D/E source identity in the 554 population.
    for label, (idx, line, sec, h) in DE_SOURCES.items():
        assert base[idx][0] == line and base[idx][1] == sec
        got = hashlib.sha256(
            base[idx][2].encode()).hexdigest()[:16]
        assert got == h, (label, got)
    checks += 1

    # 5: pair set construction and sharing counts.
    sources = {}  # label -> (segment, directions)
    for k, (_l, _s, _h, cat, pol) in SARERU.items():
        if cat != "duty":
            continue
        dirs = (("must", "mustNot") if pol == "composite"
                else ("mustNot",))
        sources[f"S{k}"] = (sareru[k][2], dirs)
    for label, (idx, _l, _s, _h) in DE_SOURCES.items():
        sources[label] = (base[idx][2], ("mustNot",))
    assert len(sources) == 45
    pairs = []
    for label, (seg, dirs) in sources.items():
        prow = {"surface_tokens": ex.surface_tokens(seg),
                "obj_tokens": ex.object_tokens(seg),
                "th_emit": set(ex.th_roles(seg)[0])}
        for mod in dirs:
            shared = sum(
                1 for j in by_mod[mod]
                if not ex.shares_no_token(prow, clauses[j]))
            assert shared == EXPECTED_SHARED[(label, mod)], \
                (label, mod, shared)
            pairs += [(label, mod, j) for j in by_mod[mod]]
    assert len(pairs) == 9075 == 6375 + 1980 + 720
    assert 6375 == 27 * 180 + 3 * 505
    assert len(set(pairs)) == 9075
    assert sum(EXPECTED_SHARED.values()) == 1023
    checks += 1

    # 6: adjudication groups partition the 9,075, all D;
    # named clauses really have the paired modality.
    pset = set(pairs)
    named = {}
    for name, data in (("COMP", COMP), ("PRIO", PRIO)):
        lst = [(label, mod, j)
               for (label, mod), js in data.items()
               for j in js]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= pset, name
        for label, mod, j in lst:
            assert clauses[j]["modality"] == mod, (label, j)
            assert live(clauses[j]), (label, j)
        named[name] = set(lst)
    assert not (named["COMP"] & named["PRIO"])
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    groups = collections.Counter(
        "COMP" if p in named["COMP"]
        else "PRIO" if p in named["PRIO"] else "DIFF"
        for p in pairs)
    assert sum(groups.values()) == 9075
    checks += 1

    # 7: remaining-sensitivity arithmetic pinned in the
    # report (segments not adjudicated as duty here).
    assert 133 - 1 - 11 == 121        # definition left
    assert 31 - 1 - 4 == 26           # explanation left
    assert 28 + 7 == 35               # clusters left
    assert 16 + 8 == 24               # される def/expl
    checks += 1

    # 8: negative controls -- a named pair outside the
    # enumerated set, or a dropped source, must be caught.
    bad = set(named["COMP"]) | {("S3", "must", 3)}
    assert not bad <= pset
    assert (len(sources) - 1) * 180 != 9075
    bad2 = set(named["PRIO"]) | {("D17", "mustNot", 9999)}
    assert not bad2 <= pset
    checks += 1

    print(f"PASS {checks} checks: sareru54 duty30 "
          f"(27 affirmative + 3 composite) = 6375 pairs, "
          f"definition clusters 11 = 1980, explanation "
          f"alt-reading 4 = 720; total 9075 "
          f"(shared 1023), groups {dict(groups)}; "
          f"C0/T0/D9075/H0 in scope only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
