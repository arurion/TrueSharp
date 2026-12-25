"""K08 compiler97 system 1/4: adjudication of plain
marker-less duty x opposite-clause pairs sharing a token,
ranks 0..499 of 12133 shared pairs (reports/
compiler97-k08-plainshare-0000-0499.md).

Population (compiler95/96 definitions, recomputed here):
554 plain segments (normative body before the 7.4 changelog
heading, fenced code excluded, section 1.2 excluded,
ex.segments split, no main marker, no ambiguous form,
ending in plain suru/to-suru); 380 duties classified at
compiler96 (affirmative 357 / prohibitive 20 / composite 3,
embedded below as DUTIES) paired against live clauses from
ex.extract (must 325 / mustNot 180, mention/historical
excluded): 72275 pairs.  Token sharing is the negation of
ex.shares_no_token with plain-side tokens built as
ex.surface_tokens / ex.object_tokens / ex.th_roles(seg)[0]:
shared 12133 (channel priority thEmit > obj > surface:
thEmit 90 / obj 864 / surface 11179), share-nothing 60142.
This slice is ranks 0..499 of the shared pairs sorted by
(channel rank thEmit=0, obj=1, surface=2, plain idx,
clause idx): all 90 thEmit pairs plus the first 410 obj
pairs.  Every pair was read and adjudicated: C (confirmed
contradiction: same actor, same condition, same object,
incompatible requirements) 0; D (no contradiction) 500,
split into rationale groups COMP 58 (complementary sides
of one mechanism / prohibition and its diagnostic
disposition), DIFF 406 (different condition, object or
action), PRIO 36 (explicit priority, exception or
no-relabel rule in the text resolves the overlap);
held (undecided) 0.  Pairs not listed in COMP/PRIO/C/HOLD
are DIFF.  This does NOT prove absence of obligation
contradiction: the remaining shared pairs, the
share-nothing layer, undecidable segments and the
classification-boundary instability remain unadjudicated.
No GA/freeze/completion declaration.  Spec SHA-256
498f574d2b6627fc1c334c6daa2a604a7c1090a806e7266e234d8f2e6b2fc63b
(measured at adjudication).
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("d04dfc0b1e920195e8f99ec4e5eb914d7eac42a7"
               "577dca6b2bd14abdd2d8ee9c")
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

# D rationale groups other than DIFF (the default):
# plain idx -> clause idx list.  COMP = complementary
# prohibition/diagnostic or one mechanism's two sides;
# PRIO = explicit priority/exception/no-relabel rule.
COMP = {
    2: [200, 201, 214, 216, 268, 374, 395, 396, 397, 499],
    14: [496],
    41: [24],
    42: [178],
    43: [33, 44, 372],
    46: [34],
    47: [34],
    52: [40],
    59: [44],
    61: [61],
    63: [61],
    65: [61],
    93: [413],
    94: [86],
    110: [413],
    119: [413],
    132: [86],
    133: [86],
    138: [86],
    142: [168],
    144: [169],
    145: [86],
    149: [227, 417, 424],
    154: [24, 173, 350],
    163: [350],
    169: [173, 350],
    177: [413],
    178: [372],
    180: [34],
    181: [267, 372],
    188: [303],
    194: [195],
    258: [228],
    293: [383],
    331: [339],
    349: [0],
    356: [0],
    515: [121, 141, 413],
    517: [413],
}
PRIO = {
    52: [372],
    86: [80, 81],
    92: [372],
    93: [496],
    110: [496],
    119: [496],
    175: [382, 383],
    177: [496],
    181: [382, 383],
    188: [194, 311, 312, 315, 316, 319, 369],
    194: [194, 315, 369],
    258: [232],
    268: [272],
    298: [300],
    474: [334],
    486: [232],
    488: [232],
    491: [232],
    494: [232],
    497: [232],
    498: [232],
    515: [129, 496],
    517: [496],
    528: [232],
}

C_PAIRS = []    # confirmed contradictions: none
HOLD_PAIRS = []  # undecided: none
EXPECTED_GROUPS = {"COMP": 58, "DIFF": 406, "PRIO": 36}
EXPECTED_SLICE = 500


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


def build(spec):
    cand = population(spec)
    _ch, _secs, clauses = ex.extract(spec)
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
    pairs, shared = [], []
    for idx, pol in DUTIES.items():
        targets = (mustnot if pol == "肯定"
                   else must if pol == "禁止的"
                   else must + mustnot)
        for ci in targets:
            pairs.append((idx, ci))
            a, b = prows[idx], clauses[ci]
            if ex.shares_no_token(a, b):
                continue
            if set(a["th_emit"]) & set(b["th_emit"]):
                ch = 0
            elif a["obj_tokens"] & b["obj_tokens"]:
                ch = 1
            else:
                ch = 2
            shared.append((ch, idx, ci))
    shared.sort()
    return cand, clauses, must, mustnot, pairs, shared


def group_of(idx, ci, comp=COMP, prio=PRIO):
    if ci in comp.get(idx, []):
        return "COMP"
    if ci in prio.get(idx, []):
        return "PRIO"
    return "DIFF"


def validate(slice_pairs, comp=COMP, prio=PRIO,
             c_pairs=C_PAIRS, hold_pairs=HOLD_PAIRS):
    """Adjudication data must cover the slice exactly:
    no omissions, no duplicates, COMP/PRIO/C/HOLD
    pairwise disjoint and inside the slice."""
    assert len(slice_pairs) == EXPECTED_SLICE
    assert len(set(slice_pairs)) == EXPECTED_SLICE, "dup"
    sset = set(slice_pairs)
    named = {}
    for name, data in (("COMP", comp), ("PRIO", prio)):
        lst = [(i, c) for i, cs in data.items() for c in cs]
        assert len(lst) == len(set(lst)), (name, "dup")
        assert set(lst) <= sset, (name, "outside slice")
        named[name] = set(lst)
    for name, lst in (("C", c_pairs), ("HOLD", hold_pairs)):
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
        and (i, c) not in named["HOLD"])
    assert dict(groups) == EXPECTED_GROUPS, groups
    assert sum(groups.values()) + len(c_pairs) \
        + len(hold_pairs) == EXPECTED_SLICE
    return groups


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() \
        == SPEC_SHA256
    cand, clauses, must, mustnot, pairs, shared = build(spec)
    # 1: population and pairing denominators
    assert len(cand) == 554
    assert len(DUTIES) == 380
    assert collections.Counter(DUTIES.values()) == {
        "肯定": 357, "禁止的": 20, "複合": 3}
    assert len(clauses) == 527
    assert len(must) == 325 and len(mustnot) == 180
    assert len(pairs) == 72275
    assert 357 * 180 + 20 * 325 + 3 * 505 == 72275
    checks += 1
    # 2: token-sharing layer split (integrator's counts)
    assert len(shared) == 12133
    assert collections.Counter(
        ch for ch, _i, _c in shared) == {
        0: 90, 1: 864, 2: 11179}
    assert len(pairs) - len(shared) == 60142
    checks += 1
    # 3: assigned slice ranks 0..499 = thEmit 90 + obj 410
    sl = shared[:500]
    assert collections.Counter(ch for ch, _i, _c in sl) == {
        0: 90, 1: 410}
    assert sl == sorted(sl)
    assert shared[499][0] == 1 and shared[500][0] == 1
    slice_pairs = [(i, c) for _ch, i, c in sl]
    assert len({i for i, _c in slice_pairs}) == 90
    assert len({c for _i, c in slice_pairs}) == 137
    assert collections.Counter(
        DUTIES[i] for i, _c in slice_pairs) == {
        "肯定": 352, "禁止的": 65, "複合": 83}
    assert collections.Counter(
        clauses[c]["modality"] for _i, c in slice_pairs) == {
        "mustNot": 367, "must": 133}
    checks += 1
    # 4: adjudication coverage: C 0 / D 500 / HOLD 0,
    #    groups COMP 58 / DIFF 406 / PRIO 36
    groups = validate(slice_pairs)
    assert C_PAIRS == [] and HOLD_PAIRS == []
    assert dict(groups) == EXPECTED_GROUPS
    checks += 1
    # 5: negative controls -- dropped pair, duplicated
    #    pair, COMP entry outside the slice, COMP/PRIO
    #    overlap and a relabelled group count are rejected
    bad_comp = {k: list(v) for k, v in COMP.items()}
    bad_comp.setdefault(2, []).append(9999)
    overlap_prio = {k: list(v) for k, v in PRIO.items()}
    first_comp = next((i, cs[0]) for i, cs in COMP.items())
    overlap_prio.setdefault(first_comp[0], []).append(
        first_comp[1])
    shrunk_comp = {k: list(v) for k, v in COMP.items()}
    shrunk_comp[first_comp[0]].remove(first_comp[1])
    for bad_slice, kw in (
            (slice_pairs[:-1], {}),
            (slice_pairs[:-1] + [slice_pairs[0]], {}),
            (slice_pairs, {"comp": bad_comp}),
            (slice_pairs, {"prio": overlap_prio}),
            (slice_pairs, {"comp": shrunk_comp}),
            (slice_pairs, {"c_pairs": [slice_pairs[0]],
                           "hold_pairs": [slice_pairs[0]]})):
        try:
            validate(bad_slice, **kw)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    checks += 1
    print(f"OK compiler97 k08 plainshare 0000-0499: "
          f"{checks} checks, C 0 / D 500 "
          f"(COMP 58 / DIFF 406 / PRIO 36) / HOLD 0; "
          f"absence of obligation contradiction NOT proven")


if __name__ == "__main__":
    main()
