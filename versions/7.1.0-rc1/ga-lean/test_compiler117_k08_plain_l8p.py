"""K08 compiler117 system 4: plain marker-less duty x
opposite-clause share-nothing layer L8 (17537 pairs),
slice L8[16453:17537] (1084 pairs, the L8 tail).

Population and re-stratification are the compiler105
definitions, recomputed here: 554 plain segments; 380
duties (affirmative 357 / prohibitive 20 / composite 3,
embedded below as DUTIES) paired against live clauses
(must 325 / mustNot 180): 72275 pairs; token-sharing
12133 (adjudicated in compiler97-102), share-nothing
60142.  Primary key is the line-distance band
L1 0-5 / L2 6-20 / L3 21-50 / L4 51-100 / L5 101-200 /
L6 201-300 / L7 301-500 / L8 501-1000 / L9 1001+;
measured sizes 630 / 925 / 2103 / 3969 / 5315 / 5119 /
8615 / 17537 / 15929 = 60142 (asserted, with the
section-relation cross-tab).  L8 relation counts are
rank2 4125 / rank3 13412 (no rank 0/1); L9 is all
rank 3 (15929 pairs, distance 1001-2147).

Within-band order (the compiler105 definition) is
(section relation rank [0 same section, 1 same first
two section components, 2 same chapter, 3 different
chapter], plain idx, clause idx), all ascending; line
distance itself is NOT a within-band key.  This slice
is L8[16453:17537] in that order, i.e. the L8 tail:
all 1084 pairs are rank 3 (different chapter), from
(distance 917, rank 3, plain 418, clause 190) to
(501, 3, 553, 460), which is also the last pair of
L8.  The previous 16453 pairs are rank2 4125 +
rank3 12328 and end at (927, 3, 418, 187); there is
no L8 remainder after this slice, so previous and
slice are disjoint with union L8 and L8 is complete
(asserted).  The next layer L9 starts at
(1043, 3, 1, 295) in the same within-band order
(asserted).  A distance-first slice at the same
offset would be a different set (overlap 352/1084,
asserted below as a guard against mixing the orders).

All 1084 pairs read and adjudicated: C (confirmed
contradiction) 0; T (normative tension) 0; D (no
contradiction) 1084; H (held) 0.  D rationale groups:
COMP 2 (same-mechanism two faces: plain 530 TH116
priority within resource accounting and plain 532
TH116 judged before TH113/TH073, each against
clause 339 known WS[]/RS[] prohibition is TH116 and
must not be avoided by a guard), PRIO 13 (explicit
priority / exception / scope carve-out: plain 527/535
context-prohibition
priority over TH069 against clause 298 TH069 must
not be collapsed to TH073; plain 535 TH022/TH032
context priority against clause 372 TH022 geometric
prohibition and clauses 382/383 TH032 composite
prohibition; plain 536 context/authority diagnostics
keep existing priority against clauses 372/382/383
(plain 521/525 against clause 300 and plain 536
against clause 304 share tokens and are not in this
share-nothing slice); plain 530 TH116 priority over TH115
against clause 212 unknown-effect TH115 must not
continue generation; plain 543 Standalone fixed
Regular style and plain 544 Standalone cmap
one-to-one mapping against clauses 419/420 Modify
Profile must not apply section 5.2 fixed values),
DIFF 1069 (different condition, object, stage or
action; including prohibitive plain 444 contour
editing outside Modify Profile scope, 447
maxp.numGlyphs/GlyphOrder invariance, 458 isolated
reference prohibition, 461 Dead exclusion limited to
the source path, 466/473/474/483 prep_call raw
boundary and tracking exclusions, none of which any
facing must clause requires violating in the same
scope).  Pairs not listed in COMP/PRIO/C/T/H are
DIFF.

The 6 undecidable segments (compiler96 idx 4, 172, 227,
317, 534, 537) are NOT in the 72275/60142 population
and remain unadjudicated; the classification-boundary
instability also remains.  Zero C/T is within this
1084-pair slice only and does NOT prove absence of
obligation contradiction: L8 is now complete in this
ordering, but L9 (15929) and the other unadjudicated
layers remain.
No GA/freeze/completion declaration; serif TH067 not
relaxed.  Spec SHA-256 pinned below.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("f332266ab30b1886a4648e62ea78cf1032582948"
               "f986e4573aa3e990ce07a2f6")
# compiler96 duty classification, embedded: idx:polarity
# (A=affirmative, P=prohibitive, X=composite)
DUTIES_RAW = (
    "1:A,2:P,5:A,6:A,7:A,9:A,10:A,12:A,13:A,14:A,15:A,16:A,18:A,19:A,20:A,21:"
    "A,22:A,23:A,24:A,25:A,26:A,28:A,29:A,30:A,31:A,33:A,35:A,36:A,37:A,38:A,"
    "41:A,42:A,43:A,44:A,46:A,47:A,48:A,51:A,52:A,53:A,54:A,55:A,56:A,57:A,58"
    ":A,59:A,60:A,61:A,62:A,63:A,64:A,65:A,66:A,67:A,68:A,69:A,70:P,71:A,73:A"
    ",74:A,75:A,76:A,84:A,85:A,86:A,88:A,89:A,90:A,91:A,92:A,93:A,94:A,98:A,9"
    "9:A,104:A,107:A,108:A,110:A,112:A,118:A,119:A,120:A,122:A,128:A,130:A,13"
    "1:A,132:A,133:A,138:A,139:A,140:A,141:A,142:A,143:A,144:A,145:A,146:A,14"
    "7:A,148:A,149:A,150:A,153:A,154:A,155:A,157:A,158:A,160:A,162:A,163:A,16"
    "4:A,166:A,167:A,169:A,173:A,174:A,175:A,176:A,177:A,178:A,179:A,180:A,18"
    "1:A,182:A,184:A,185:A,186:A,187:A,188:X,189:A,190:A,191:A,192:A,193:A,19"
    "4:P,195:A,196:A,197:A,198:X,199:A,200:A,201:P,202:A,203:P,206:A,207:A,21"
    "0:A,211:P,212:A,213:A,214:A,215:P,216:A,217:A,218:A,228:A,229:A,230:A,23"
    "2:P,239:A,258:X,259:A,260:A,261:A,262:A,264:A,265:A,267:A,268:A,269:A,27"
    "2:A,273:A,274:A,275:A,276:A,277:A,279:A,280:A,281:A,283:A,284:A,285:A,28"
    "6:A,287:A,288:A,289:A,291:A,292:A,293:A,294:A,296:A,297:A,298:A,299:A,30"
    "0:A,301:A,302:A,303:A,304:A,306:A,307:A,308:A,310:A,311:A,312:A,313:A,31"
    "4:A,315:A,316:A,329:A,331:A,332:P,336:A,338:A,340:A,341:A,342:A,344:A,34"
    "5:A,346:A,347:A,348:P,349:A,350:A,352:A,353:A,354:A,355:A,356:A,357:A,35"
    "8:A,359:A,360:A,361:A,366:A,367:A,368:A,369:A,370:A,371:A,372:A,374:A,37"
    "5:A,376:A,377:A,378:A,379:A,380:A,381:A,382:P,384:A,385:A,386:A,387:A,38"
    "8:A,390:A,391:A,392:A,394:A,395:A,396:A,398:A,400:A,402:A,403:A,407:A,40"
    "8:A,415:A,416:P,418:A,419:A,420:A,421:A,422:A,423:A,424:A,425:A,426:A,42"
    "7:A,428:A,429:A,430:A,431:A,432:A,435:A,438:A,439:A,440:A,441:A,442:A,44"
    "3:A,444:P,445:A,446:A,447:P,448:A,449:A,450:A,451:A,453:A,454:A,455:A,45"
    "6:A,457:A,458:P,459:A,460:A,461:P,464:A,465:A,466:P,467:A,468:A,469:A,47"
    "0:A,471:A,472:A,473:P,474:P,475:A,476:A,477:A,478:A,479:A,480:A,481:A,48"
    "2:A,483:P,485:A,486:A,488:A,489:A,490:A,491:A,492:A,493:A,494:A,495:A,49"
    "6:A,497:A,498:A,499:A,500:A,501:A,502:A,504:A,505:A,506:A,507:A,508:A,50"
    "9:A,510:A,511:A,512:A,514:A,515:A,516:A,517:A,518:A,519:A,521:A,522:A,52"
    "3:A,524:A,525:A,526:A,527:A,528:A,530:A,531:A,532:A,535:A,536:A,543:A,54"
    "4:A,548:A,549:A,550:A,551:A,552:A,553:A,"
)

_POL = {"A": "肯定", "P": "禁止的", "X": "複合"}
DUTIES = {int(t.split(":")[0]): _POL[t.split(":")[1]]
          for t in DUTIES_RAW.split(",") if t}
UNDECIDABLE = [4, 172, 227, 317, 534, 537]

BANDS = [(0, 5), (6, 20), (21, 50), (51, 100),
         (101, 200), (201, 300), (301, 500),
         (501, 1000), (1001, 10 ** 9)]
EXPECTED_BANDS = [630, 925, 2103, 3969, 5315, 5119,
                  8615, 17537, 15929]
EXPECTED_REL = [
    {0: 584, 1: 24, 2: 20, 3: 2},
    {0: 447, 1: 255, 2: 189, 3: 34},
    {0: 589, 1: 598, 2: 750, 3: 166},
    {0: 194, 1: 1110, 2: 2254, 3: 411},
    {0: 96, 1: 1098, 2: 2963, 3: 1158},
    {1: 423, 2: 2657, 3: 2039},
    {2: 3677, 3: 4938},
    {2: 4125, 3: 13412},
    {3: 15929},
]
# L8 slice boundary in (rank, plain idx, clause idx)
# order: previous = L8[0:16453] (rank2 4125 +
# rank3 12328), slice = L8[16453:17537] (all rank 3,
# the L8 tail; no L8 remainder).  Next layer L9
# (15929 pairs, all rank 3) starts at L9[0] below.
SLICE_OFFSET = 16453
SLICE_SIZE = 1084
L8_SIZE = 17537
PREV_LAST = (927, 3, 418, 187)  # (distance, rank, plain, clause)
SLICE_FIRST = (917, 3, 418, 190)
SLICE_LAST = (501, 3, 553, 460)  # also L8[-1]
L9_FIRST = (1043, 3, 1, 295)  # L9[0]
EXPECTED_PREV_REL = {2: 4125, 3: 12328}
EXPECTED_SLICE_REL = {3: 1084}
EXPECTED_L9_REL = {3: 15929}

COMP = {
    530: [339],
    532: [339],
}
PRIO = {
    527: [298],
    530: [212],
    535: [298, 372, 382, 383],
    536: [372, 382, 383],
    543: [419, 420],
    544: [419, 420],
}
C_PAIRS = []
T_PAIRS = []
H_PAIRS = []
EXPECTED_GROUPS = {"COMP": 2, "PRIO": 13, "DIFF": 1069}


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


def rel_rank(psec, csec):
    if psec == csec:
        return 0
    a = [int(x) for x in psec.split(".")]
    b = [int(x) for x in csec.split(".")]
    if len(a) >= 2 and len(b) >= 2 and a[:2] == b[:2]:
        return 1
    if a[0] == b[0]:
        return 2
    return 3


def build(spec):
    cand = population(spec)
    _ch, secs, clauses = ex.extract(spec)
    live = lambda c: not c["mention"] and not c["historical"]
    must = [i for i, c in enumerate(clauses)
            if live(c) and c["modality"] == "must"]
    mustnot = [i for i, c in enumerate(clauses)
               if live(c) and c["modality"] == "mustNot"]
    prows = {}
    for idx in DUTIES:
        seg = cand[idx][2]
        prows[idx] = {
            "surface_tokens": ex.surface_tokens(seg),
            "obj_tokens": ex.object_tokens(seg),
            "th_emit": set(ex.th_roles(seg)[0])}
    pairs, shared, noshare = [], [], []
    for idx, pol in DUTIES.items():
        targets = (mustnot if pol == "肯定"
                   else must if pol == "禁止的"
                   else must + mustnot)
        for ci in targets:
            pairs.append((idx, ci))
            if ex.shares_no_token(prows[idx], clauses[ci]):
                d = abs(cand[idx][0] - clauses[ci]["line"])
                r = rel_rank(cand[idx][1],
                             secs[clauses[ci]["sec_idx"]])
                noshare.append((d, r, idx, ci))
            else:
                shared.append((idx, ci))
    return cand, clauses, must, mustnot, pairs, shared, noshare


def band_of(d):
    for k, (lo, hi) in enumerate(BANDS):
        if lo <= d <= hi:
            return k
    raise AssertionError(d)


def within_band_order(band):
    """Defined order: (rank, plain idx, clause idx)."""
    return sorted(band, key=lambda x: (x[1], x[2], x[3]))


def group_of(idx, ci, comp=COMP, prio=PRIO):
    if ci in comp.get(idx, []):
        return "COMP"
    if ci in prio.get(idx, []):
        return "PRIO"
    return "DIFF"


def validate(slice_pairs, comp=COMP, prio=PRIO,
             c_pairs=C_PAIRS, t_pairs=T_PAIRS,
             h_pairs=H_PAIRS):
    assert len(slice_pairs) == SLICE_SIZE
    assert len(set(slice_pairs)) == SLICE_SIZE, "dup"
    sset = set(slice_pairs)
    named = {}
    for name, data in (("COMP", comp), ("PRIO", prio)):
        lst = [(i, c) for i, cs in data.items() for c in cs]
        assert len(lst) == len(set(lst)), (name, "dup")
        assert set(lst) <= sset, (name, "outside slice")
        named[name] = set(lst)
    for name, lst in (("C", c_pairs), ("T", t_pairs),
                      ("H", h_pairs)):
        assert len(lst) == len(set(lst)), (name, "dup")
        assert set(lst) <= sset, (name, "outside slice")
        named[name] = set(lst)
    names = list(named)
    for x in range(len(names)):
        for y in range(x + 1, len(names)):
            assert not (named[names[x]] & named[names[y]]), \
                (names[x], names[y], "overlap")
    groups = collections.Counter(
        group_of(i, c, comp, prio)
        for i, c in slice_pairs
        if (i, c) not in named["C"]
        and (i, c) not in named["T"]
        and (i, c) not in named["H"])
    assert {k: groups.get(k, 0) for k in EXPECTED_GROUPS} \
        == EXPECTED_GROUPS, groups
    assert (sum(groups.values()) + len(c_pairs)
            + len(t_pairs) + len(h_pairs) == SLICE_SIZE)
    return groups




def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() \
        == SPEC_SHA256
    (cand, clauses, must, mustnot, pairs, shared,
     noshare) = build(spec)
    # 1: population and pairing denominators
    assert len(cand) == 554
    assert len(DUTIES) == 380
    assert collections.Counter(DUTIES.values()) == {
        "肯定": 357, "禁止的": 20, "複合": 3}
    assert not (set(UNDECIDABLE) & set(DUTIES))
    assert len(clauses) == 527
    assert len(must) == 325 and len(mustnot) == 180
    assert len(pairs) == 72275
    assert len(shared) == 12133
    assert len(noshare) == 60142
    checks += 1
    # 2: bands partition share-nothing, no overlap/omission
    bands = [[] for _ in BANDS]
    for d, r, i, c in noshare:
        bands[band_of(d)].append((d, r, i, c))
    assert [len(b) for b in bands] == EXPECTED_BANDS
    assert sum(EXPECTED_BANDS) == 60142
    assert [dict(sorted(collections.Counter(
        r for _d, r, _i, _c in b).items()))
        for b in bands] == EXPECTED_REL
    flat = [(i, c) for b in bands for _d, _r, i, c in b]
    assert len(flat) == len(set(flat)) == 60142
    assert set(flat) == {(i, c) for _d, _r, i, c in noshare}
    checks += 1
    # 3: L8 slice boundary in defined within-band order;
    # previous / slice disjoint, union = L8 (L8 tail,
    # no remainder); next layer L9 head confirmed
    l8 = within_band_order(bands[7])
    l9 = within_band_order(bands[8])
    assert len(l8) == L8_SIZE
    assert all(501 <= d <= 1000 for d, _r, _i, _c in l8)
    assert l8 == sorted(l8, key=lambda x: (x[1], x[2], x[3]))
    prev = l8[:SLICE_OFFSET]
    sl = l8[SLICE_OFFSET:SLICE_OFFSET + SLICE_SIZE]
    nxt = l8[SLICE_OFFSET + SLICE_SIZE:]
    assert len(prev) == 16453 and len(sl) == 1084
    assert len(nxt) == 0, "L8 remainder must be empty"
    assert prev[-1] == PREV_LAST, prev[-1]
    assert sl[0] == SLICE_FIRST, sl[0]
    assert sl[-1] == SLICE_LAST, sl[-1]
    assert l8[-1] == SLICE_LAST, l8[-1]
    # rank2 block (4125 pairs) ends before this slice
    assert l8[4124][1] == 2 and l8[4125][1] == 3
    assert all(r == 3 for _d, r, _i, _c in sl)
    for part, exp in ((prev, EXPECTED_PREV_REL),
                      (sl, EXPECTED_SLICE_REL),
                      (l9, EXPECTED_L9_REL)):
        assert dict(sorted(collections.Counter(
            r for _d, r, _i, _c in part).items())) == exp
    pset = {(i, c) for _d, _r, i, c in prev}
    sset = {(i, c) for _d, _r, i, c in sl}
    assert not (pset & sset), "prev/slice overlap"
    assert pset | sset == {(i, c) for _d, _r, i, c in l8}
    # next layer L9 head in the same within-band order
    assert len(l9) == 15929
    assert all(1001 <= d for d, _r, _i, _c in l9)
    assert min(d for d, _r, _i, _c in l9) == 1001
    assert max(d for d, _r, _i, _c in l9) == 2147
    assert l9 == sorted(l9, key=lambda x: (x[1], x[2], x[3]))
    assert l9[0] == L9_FIRST, l9[0]
    assert not (sset & {(i, c) for _d, _r, i, c in l9})
    # guard: a distance-first slice is a different set
    dist_first = {(i, c) for _d, _r, i, c in
                  sorted(bands[7])[SLICE_OFFSET:
                                    SLICE_OFFSET + SLICE_SIZE]}
    assert len(sset & dist_first) == 352
    checks += 1
    # 4: slice composition
    slice_pairs = [(i, c) for _d, _r, i, c in sl]
    assert len({i for i, _c in slice_pairs}) == 57
    assert len({c for _i, c in slice_pairs}) == 92
    assert collections.Counter(
        DUTIES[i] for i, _c in slice_pairs) == {
        "肯定": 987, "禁止的": 97}
    assert collections.Counter(
        clauses[c]["modality"] for _i, c in slice_pairs) == {
        "mustNot": 987, "must": 97}
    assert min(d for d, _r, _i, _c in sl) == 501
    assert max(d for d, _r, _i, _c in sl) == 1000
    checks += 1
    # 5: adjudication coverage C0/T0/D1084/H0
    groups = validate(slice_pairs)
    assert C_PAIRS == [] and T_PAIRS == [] and H_PAIRS == []
    assert {k: groups.get(k, 0) for k in EXPECTED_GROUPS} \
        == EXPECTED_GROUPS
    checks += 1
    # 6: negative controls
    bad_prio = {k: list(v) for k, v in PRIO.items()}
    bad_prio.setdefault(527, []).append(9999)
    overlap_comp = {k: list(v) for k, v in COMP.items()}
    overlap_comp[530].append(339)
    shrunk = {k: list(v) for k, v in COMP.items()}
    shrunk[530].remove(339)
    extra_comp = {k: list(v) for k, v in COMP.items()}
    extra_comp[530].append(211)
    # previous part's last pair must not validate as
    # slice (swap out the COMP pair so counts also break)
    shifted = [p for p in slice_pairs if p != (530, 339)]
    shifted.append((418, 187))
    # next layer L9's first pair likewise (L8 has no
    # remainder, so the next pair overall is L9[0])
    shifted_next = [p for p in slice_pairs
                    if p != (532, 339)]
    shifted_next.append((1, 295))
    for bad_slice, kw in (
            (slice_pairs[:-1], {}),
            (slice_pairs[:-1] + [slice_pairs[0]], {}),
            (shifted, {}),
            (shifted_next, {}),
            (slice_pairs, {"prio": bad_prio}),
            (slice_pairs, {"comp": overlap_comp}),
            (slice_pairs, {"comp": shrunk}),
            (slice_pairs, {"comp": extra_comp}),
            (slice_pairs, {"c_pairs": [slice_pairs[0]],
                           "h_pairs": [slice_pairs[0]]})):
        try:
            validate(bad_slice, **kw)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    checks += 1
    print(f"OK compiler117 k08 plain L8[16453:17537]: "
          f"{checks} checks, bands {EXPECTED_BANDS}, "
          f"C 0 / T 0 / D 1084 (COMP 2 / PRIO 13 / "
          f"DIFF 1069) / H 0; L8 complete (prev 16453 "
          f"+ slice 1084), L9 15929 remains; absence "
          f"of obligation contradiction NOT proven")

if __name__ == "__main__":
    main()
