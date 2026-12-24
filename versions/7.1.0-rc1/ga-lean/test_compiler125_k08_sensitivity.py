"""K08 compiler125: sensitivity axes advanced (affirmative
alternative reading only; current classification and the final
population are unchanged).

(1) される-expansion definition 16 + explanation 8 segments
    (compiler124 classification) read as affirmative duty
    x live mustNot180 = 4,320 pairs.
(2) Definition-exclusion sensitivity, abstract-transition /
    set-determination cluster 28 segments (compiler122-boundary
    sensitivity cluster, left unadjudicated in compiler124)
    read as affirmative duty x live mustNot180 = 5,040 pairs.
(3) Classification alternative reading, the remaining
    explanation 26 segments (of 31; idx4 in compiler123 and
    idx124/205/362/406 in compiler124 already done) read as
    affirmative duty x live mustNot180 = 4,680 pairs.

Grand total adjudicated here: 14,040 pairs,
C0/T0/D14,040/H0 within this scope only (COMP 184 / PRIO 167 /
DIFF 13689; near candidates by shared identifier / TH code /
subject keyword / same line were read, see
reports/compiler125-k08.md).  This does NOT prove absence of
obligation contradictions: the 含有 population expansion
(298 segments beyond the される union, unclassified),
definition 93 segments not yet read as duty (pure-permission /
exemption 7 + outside-cluster 86), the composite (must-side)
direction of every alternative reading here and in
compiler123/124, and Lean compilation remain.
No GA/freeze/completion claim; serif TH067 not relaxed;
spec text unchanged.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("556240c1d62a69ec6210a2dbbc0c79164cae0443"
               "4f8f7c75856e1095bac800e4")

# label: (kind, source idx, line, section,
#         segment sha256[:16], token-sharing mustNot count)
# SD/SE idx are される-expansion extraction order (S0..S53);
# A/E idx are plain idx in the 554 population.
SOURCES = {
    'SD0': ('sareru_definition', 0, 84, '2.2', '60f6515da0a9089f', 3),
    'SD1': ('sareru_definition', 1, 91, '2.4', '9e7c066986e8b65d', 6),
    'SD2': ('sareru_definition', 2, 100, '2.5.1', '163182298d576b02', 2),
    'SD5': ('sareru_definition', 5, 196, '2.7', 'e3b0c2ca70dc9600', 2),
    'SD6': ('sareru_definition', 6, 211, '3.1', '459858e859aafdb1', 5),
    'SD10': ('sareru_definition', 10, 504, '3.7', 'e5b287692b4b4d49', 7),
    'SD11': ('sareru_definition', 11, 518, '3.7', 'c03e54d65312b25e', 2),
    'SD12': ('sareru_definition', 12, 537, '3.8', 'f77b6920630a9c48', 12),
    'SD13': ('sareru_definition', 13, 827, '5.2', '07ee919de8cde14f', 54),
    'SD21': ('sareru_definition', 21, 984, '5.2.2', '05ae236cce2c8f46', 28),
    'SD26': ('sareru_definition', 26, 1121, '5.4', '797c75a552c740a5', 12),
    'SD31': ('sareru_definition', 31, 1177, '5.5.1', '043e206d2cf24445', 58),
    'SD36': ('sareru_definition', 36, 1197, '5.5.2', '2c3c5b8bb4edb67c', 14),
    'SD48': ('sareru_definition', 48, 1666, '5.7.7.4', '0a54b9f994df3486', 23),
    'SD51': ('sareru_definition', 51, 1819, '7.1', '6759df7212079351', 30),
    'SD53': ('sareru_definition', 53, 2107, '7.3.5', 'acf52104c27bf732', 40),
    'SE24': ('sareru_explanation', 24, 1101, '5.3', '116999a2fec41b8b', 10),
    'SE33': ('sareru_explanation', 33, 1181, '5.5.1', '37378b645ce3958b', 28),
    'SE37': ('sareru_explanation', 37, 1248, '5.5.3', '24978faa019ecd39', 23),
    'SE38': ('sareru_explanation', 38, 1256, '5.5.4', 'a6c5a1f4c2e32cde', 9),
    'SE39': ('sareru_explanation', 39, 1257, '5.5.4', 'ee37fb217716ba82', 35),
    'SE45': ('sareru_explanation', 45, 1376, '5.6.2', '2865c6f260a055ca', 29),
    'SE46': ('sareru_explanation', 46, 1606, '5.7.6.4', '5c54707a500b6bd2', 38),
    'SE52': ('sareru_explanation', 52, 2022, '7.3.2', '6ac4f01876e7ea92', 0),
    'A80': ('abstract_definition', 80, 388, '3.5.1', 'c3570327421fdd4b', 38),
    'A82': ('abstract_definition', 82, 389, '3.5.1', 'cc50145895cafea0', 9),
    'A83': ('abstract_definition', 83, 390, '3.5.1', '54d4fb9da18fd357', 38),
    'A234': ('abstract_definition', 234, 904, '5.2', 'a5f25247f845e155', 4),
    'A235': ('abstract_definition', 235, 905, '5.2', 'a312e6b88a52da32', 44),
    'A236': ('abstract_definition', 236, 906, '5.2', '4b84e90962367641', 6),
    'A237': ('abstract_definition', 237, 911, '5.2', 'b9e172e308c757f7', 51),
    'A238': ('abstract_definition', 238, 913, '5.2', '5ea9f8210d05cf4a', 8),
    'A240': ('abstract_definition', 240, 915, '5.2', '2c14ce2efa9349ff', 11),
    'A241': ('abstract_definition', 241, 917, '5.2', '5f44e5a93f07cb45', 25),
    'A242': ('abstract_definition', 242, 920, '5.2', 'ca4086dcd2212e03', 11),
    'A243': ('abstract_definition', 243, 929, '5.2', 'ee6900d72e98a4ed', 7),
    'A244': ('abstract_definition', 244, 929, '5.2', 'e31674b136978360', 24),
    'A245': ('abstract_definition', 245, 930, '5.2', '662085e975a1f8ce', 19),
    'A246': ('abstract_definition', 246, 932, '5.2', 'fa8c11a919380917', 20),
    'A247': ('abstract_definition', 247, 933, '5.2', '41cc1ac58b7a151c', 2),
    'A248': ('abstract_definition', 248, 934, '5.2', 'b6e85e64763ad21e', 18),
    'A249': ('abstract_definition', 249, 938, '5.2', 'af6df69df94f6b1c', 44),
    'A250': ('abstract_definition', 250, 939, '5.2', '76605de107426e71', 41),
    'A251': ('abstract_definition', 251, 946, '5.2', 'f62585c0a11b8226', 6),
    'A252': ('abstract_definition', 252, 947, '5.2', 'f659a6193b426a3f', 4),
    'A253': ('abstract_definition', 253, 949, '5.2', '6ee6e3af5a6ab640', 39),
    'A254': ('abstract_definition', 254, 959, '5.2', 'ea34ea7263b6777e', 12),
    'A255': ('abstract_definition', 255, 961, '5.2', '71cdd02161812e9c', 39),
    'A256': ('abstract_definition', 256, 962, '5.2', 'a70f3223e63ab4d2', 45),
    'A257': ('abstract_definition', 257, 962, '5.2', '274e4dee0d7ad72c', 10),
    'A322': ('abstract_definition', 322, 1146, '5.5.1', '14ebbcda00bd46bb', 0),
    'A323': ('abstract_definition', 323, 1146, '5.5.1', '855df29df6f4432f', 11),
    'E0': ('explanation', 0, 15, '1.1', '2a4031c3781cf0ef', 32),
    'E3': ('explanation', 3, 22, '1.1', 'aa9ada8d43bd19fd', 22),
    'E32': ('explanation', 32, 162, '2.6.1', 'd448281a2ad00949', 5),
    'E49': ('explanation', 49, 243, '3.2.2', '79ed14bde90a4a39', 7),
    'E78': ('explanation', 78, 383, '3.5.1', 'f0751516b578526d', 8),
    'E129': ('explanation', 129, 465, '3.6.1', '06ebafff1ac6d03d', 20),
    'E225': ('explanation', 225, 868, '5.2', 'f713afd4fe4eddbf', 28),
    'E226': ('explanation', 226, 885, '5.2', '21d77b5157972a6b', 12),
    'E263': ('explanation', 263, 967, '5.2.1', '00d026d5087046a7', 4),
    'E266': ('explanation', 266, 979, '5.2.2', '18793d95dacb07b0', 4),
    'E278': ('explanation', 278, 1022, '5.2.5', 'acc9b972b11bb7c7', 5),
    'E305': ('explanation', 305, 1090, '5.3', '38e8131e9631291d', 67),
    'E328': ('explanation', 328, 1147, '5.5.1', 'ee01108cbfa1016a', 18),
    'E404': ('explanation', 404, 1376, '5.6.2', 'c3ed2882d12f3ba7', 19),
    'E411': ('explanation', 411, 1403, '5.6.2', '3155fa578d69015c', 23),
    'E413': ('explanation', 413, 1405, '5.6.2', '73e71751bcd06861', 2),
    'E417': ('explanation', 417, 1439, '5.7.1.2', '6f9f254c36adf193', 12),
    'E434': ('explanation', 434, 1520, '5.7.4.1', 'b2eb027b00a39657', 15),
    'E437': ('explanation', 437, 1530, '5.7.4.2', '88e781fb63019d3f', 7),
    'E452': ('explanation', 452, 1567, '5.7.6.1', '803665914f966391', 31),
    'E484': ('explanation', 484, 1612, '5.7.6.4', '9bbaa7e2929bc0fd', 7),
    'E503': ('explanation', 503, 1666, '5.7.7.4', '295e00fc9dc9a840', 32),
    'E529': ('explanation', 529, 1760, '7.1', 'beee709f1fa6f81b', 13),
    'E538': ('explanation', 538, 1928, '7.2', '6c28e6fbdbbd18ac', 42),
    'E539': ('explanation', 539, 1929, '7.2', '097417dc30122b86', 63),
    'E540': ('explanation', 540, 1930, '7.2', 'c27b8db9975496ce', 60),
}

# Adjudication groups (all D).  COMP = complementary sides
# of one mechanism / same-direction requirement; PRIO =
# explicit condition, scope or priority carve-out resolves
# the overlap; every other pair is DIFF (different action,
# object, condition or stage).  Clause idx are live-clause
# extraction order.  See reports/compiler125-k08.md.
COMP = {
    'SD1': [22, 24, 185],
    'SD2': [22],
    'SD6': [185],
    'SD11': [173, 180, 350],
    'SD12': [227, 417],
    'SD13': [2, 178, 212, 229, 231, 232, 417],
    'SD31': [343, 344],
    'SD36': [180],
    'SD48': [227, 417, 479],
    'SD51': [467, 468, 503, 505],
    'SD53': [2, 212, 229, 231, 232, 417],
    'SE37': [212, 333, 337, 343],
    'SE45': [2, 508],
    'A80': [80, 81, 212, 333, 337],
    'A82': [155],
    'A83': [72, 73, 80, 81, 155, 212, 333, 337],
    'A234': [212, 229, 258],
    'A235': [211, 212, 229, 258],
    'A236': [211, 212, 229, 258],
    'A237': [212, 229, 333, 337],
    'A238': [212, 229],
    'A240': [212, 229],
    'A241': [178, 212, 229],
    'A242': [212, 229, 258],
    'A243': [212, 229],
    'A244': [211, 212, 229, 258, 337],
    'A245': [212, 229, 413],
    'A246': [212, 229],
    'A247': [258],
    'A248': [212, 229, 258],
    'A249': [212, 229, 258],
    'A250': [2, 211, 212, 229, 258],
    'A252': [212, 337],
    'A253': [212, 229],
    'A254': [212, 229],
    'A255': [229, 413],
    'A256': [212, 229, 258, 333, 337],
    'A257': [82, 507, 508],
    'A322': [333, 337, 339, 357],
    'A323': [333, 337, 339],
    'E0': [2],
    'E3': [2],
    'E32': [422, 423],
    'E129': [138, 152],
    'E225': [2, 229, 231, 232, 417],
    'E278': [281, 284],
    'E305': [86, 87],
    'E328': [333, 337, 339, 357],
    'E404': [2, 233, 508],
    'E411': [2, 229, 231, 232, 417, 472, 473],
    'E413': [494, 495, 505],
    'E417': [488, 489],
    'E434': [115, 116],
    'E437': [115, 116, 150],
    'E452': [450, 451],
    'E503': [220, 419, 420, 444, 445],
    'E529': [153, 422, 423],
    'E538': [82, 507, 508],
    'E539': [82, 170, 507, 508],
    'E540': [82, 507, 508],
}
PRIO = {
    'SD1': [173, 350],
    'SD6': [22, 24],
    'SD10': [10, 175],
    'SD11': [182],
    'SD12': [50, 486],
    'SD13': [135, 234, 486],
    'SD21': [267, 272, 376, 382, 383, 447, 486],
    'SD31': [227, 333, 337, 458, 486],
    'SD36': [173, 182, 350],
    'SD48': [220, 372, 382, 383, 419, 420, 444, 445],
    'SD51': [422, 423],
    'SD53': [135, 234, 486],
    'SE24': [86, 87, 318],
    'SE33': [227, 344, 372, 507],
    'SE37': [344],
    'SE38': [197, 234, 372],
    'SE39': [227, 344, 372, 382, 383],
    'SE45': [135],
    'SE46': [173, 180, 182, 350, 460, 463],
    'A80': [171, 240],
    'A82': [126, 170, 240, 269, 372],
    'A83': [170, 240, 269],
    'A235': [234],
    'A237': [234, 344],
    'A240': [234],
    'A241': [234, 344],
    'A242': [234, 330, 424, 508],
    'A243': [330],
    'A244': [240],
    'A245': [234],
    'A246': [234, 413],
    'A248': [234, 330],
    'A249': [135, 234],
    'A250': [234, 508],
    'A251': [163, 306, 318, 330],
    'A252': [163, 306],
    'A253': [306, 318, 330],
    'A254': [306, 318, 330],
    'A255': [212, 234],
    'A256': [234, 344, 424, 458],
    'A257': [212, 240],
    'A322': [135],
    'A323': [234, 458],
    'E0': [4, 5],
    'E3': [0, 358, 508],
    'E49': [163, 306, 318, 330],
    'E78': [7, 220],
    'E225': [135, 234, 486],
    'E226': [115, 116, 150, 232],
    'E263': [318],
    'E266': [444, 445],
    'E305': [318, 330, 376, 382, 383],
    'E404': [135],
    'E411': [135, 234, 486],
    'E417': [429],
    'E434': [7, 220],
    'E437': [7, 220],
    'E452': [485, 486],
    'E484': [186, 229, 460, 463],
    'E503': [422, 423],
    'E538': [212, 387],
    'E539': [212, 382, 383],
    'E540': [212, 387],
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
    checks += 1

    # 3: source identity and kind counts (24 + 28 + 26).
    kinds = collections.Counter(v[0] for v in SOURCES.values())
    assert kinds == {"sareru_definition": 16,
                      "sareru_explanation": 8,
                      "abstract_definition": 28,
                      "explanation": 26}, kinds
    # abstract cluster is exactly the compiler122-boundary
    # sensitivity list; explanation list is the 31 minus the
    # five already adjudicated (4/124/205/362/406).
    assert sorted(v[1] for v in SOURCES.values()
                  if v[0] == "abstract_definition") == \
        [80, 82, 83] + list(range(234, 239)) \
        + list(range(240, 258)) + [322, 323]
    assert sorted(v[1] for v in SOURCES.values()
                  if v[0] == "explanation") == \
        [0, 3, 32, 49, 78, 129, 225, 226, 263, 266, 278,
         305, 328, 404, 411, 413, 417, 434, 437, 452, 484,
         503, 529, 538, 539, 540]
    for label, (kind, idx, line, sec, h, _sh) in \
            SOURCES.items():
        pool = sareru if kind.startswith("sareru") else base
        assert pool[idx][0] == line and pool[idx][1] == sec, \
            label
        got = hashlib.sha256(
            pool[idx][2].encode()).hexdigest()[:16]
        assert got == h, (label, got)
    checks += 1

    # 4: pair set construction and sharing counts.
    pairs = []
    for label, (kind, idx, _l, _s, _h, shared_exp) in \
            SOURCES.items():
        pool = sareru if kind.startswith("sareru") else base
        seg = pool[idx][2]
        prow = {"surface_tokens": ex.surface_tokens(seg),
                "obj_tokens": ex.object_tokens(seg),
                "th_emit": set(ex.th_roles(seg)[0])}
        shared = sum(
            1 for j in by_mod["mustNot"]
            if not ex.shares_no_token(prow, clauses[j]))
        assert shared == shared_exp, (label, shared)
        pairs += [(label, j) for j in by_mod["mustNot"]]
    assert len(pairs) == 14040 == 4320 + 5040 + 4680
    assert len(set(pairs)) == 14040
    assert sum(v[5] for v in SOURCES.values()) == \
        1614
    checks += 1

    # 5: adjudication groups partition the 14,040, all D;
    # named clauses really are live mustNot.
    pset = set(pairs)
    named = {}
    for name, data in (("COMP", COMP), ("PRIO", PRIO)):
        lst = [(label, j)
               for label, js in data.items() for j in js]
        assert len(lst) == len(set(lst)), name
        assert set(lst) <= pset, name
        for label, j in lst:
            assert clauses[j]["modality"] == "mustNot", \
                (label, j)
            assert live(clauses[j]), (label, j)
        named[name] = set(lst)
    assert not (named["COMP"] & named["PRIO"])
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    groups = collections.Counter(
        "COMP" if p in named["COMP"]
        else "PRIO" if p in named["PRIO"] else "DIFF"
        for p in pairs)
    assert groups == {"COMP": 184, "PRIO": 167,
                       "DIFF": 13689}, groups
    checks += 1

    # 6: remaining-sensitivity arithmetic pinned in the
    # report (segments not adjudicated as duty here).
    assert 121 - 28 == 93             # definition left
    assert 93 == 7 + 86               # pure-perm + outside
    assert 26 - 26 == 0               # explanation left
    assert 16 + 8 - 24 == 0           # される def/expl left
    checks += 1

    # 7: negative controls -- a named pair outside the
    # enumerated set, or a dropped source, must be caught.
    bad = set(named["COMP"]) | {("SD0", 3)}
    assert not bad <= pset
    assert (len(SOURCES) - 1) * 180 != 14040
    bad2 = set(named["PRIO"]) | {("E0", 9999)}
    assert not bad2 <= pset
    checks += 1

    print(f"PASS {checks} checks: sareru def16+expl8 = 4320, "
          f"abstract-transition definition 28 = 5040, "
          f"explanation remaining 26 = 4680; total 14040 "
          f"(shared {sum(v[5] for v in SOURCES.values())}), "
          f"groups {dict(groups)}; "
          f"C0/T0/D14040/H0 in scope only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
