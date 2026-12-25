"""K08 compiler122 system 1: classification of the 6
previously undecidable plain marker-less candidates
(compiler96 idx 4, 172, 227, 317, 534, 537) and
adjudication of the opposing pairs newly arising from
the ones now classified as duties.

Classification (report:
reports/compiler122-k08-undecidable.md):
- idx 4   explanation (design-adoption stance in 1.1;
  no duty-bearer / trigger / compliance test distinct
  from the selector semantics defined elsewhere)
- idx 172 duty, affirmative, source author (compiler
  enforces by non-inheritance + flag diagnostics):
  explicit unsafe(...) in each context if inheritance
  is needed
- idx 227 definition (tail fragment of the S_h width
  adjustment formula, restored from the same line)
- idx 317 definition (scope/applicability definition:
  meta subject "this item" fixes the target range of
  the shadow save/restore provisions; the save/restore
  acts themselves are MUST elsewhere)
- idx 534 duty, affirmative, spec maintainer: fix
  registry/body diagnostic-code mismatches as spec
  inconsistencies (flanked by MUST consistency and
  MUST NOT freeze-with-discrepancy)
- idx 537 duty, affirmative, implementation: TH238 is
  a warning and output is generated (mixed
  classification + behaviour clause; cf. plain idx
  311/524 "warning only -> generate output", both
  classified duties in compiler96)

New opposing pairs: the 3 affirmative duties against
live mustNot clauses (180) = 540 pairs.  All read and
adjudicated D (no contradiction): COMP 4 / PRIO 23 /
DIFF 513; C 0 / T 0 / H 0 within these 540 pairs only.
The 3 non-duties add no pairs.  This does NOT prove
absence of obligation contradiction: the
classification-boundary unification over the other
548 plain candidates remains unfinished, so the duty
population itself can still move.  No GA/freeze/
completion declaration; serif TH067 not relaxed.
Spec SHA-256 pinned below (current measured value;
integration follows mechanically for changelog-only
spec edits).
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex  # noqa: E402

SPEC_SHA256 = ("d04dfc0b1e920195e8f99ec4e5eb914d7eac42a7"
               "577dca6b2bd14abdd2d8ee9c")

# idx: (line, section, segment, classification,
#       polarity or None, bearer or None)
SIX = {
    4: (24, "1.1",
        "頂点番号のハードコードを排し、幾何学的意味"
        "（外側輪郭、極値点、対称ペア）に基づいた"
        "トポロジーセレクタを採用する。",
        "説明", None, None),
    172: (529, "3.7",
          "継承が必要な場合は、各文脈で明示する。",
          "義務", "肯定", "ソース作者"),
    227: (886, "5.2",
          ")$ とする。",
          "定義", None, None),
    317: (1139, "5.5.1",
          "**シャドウ保証と未知Storage書き込み"
          "（対象範囲・`asm` `WS[]`／`RS[]` の退避復元）**: "
          "本項は下記「グローバル永続境界」2項のシャドウ"
          "保存・復元の対象範囲を確定するものであり、"
          "同項の保存・復元命令列、スタックピーク、"
          "命令長算入はそのまま適用する。",
          "定義", None, None),
    534: (1779, "7.1",
          "登録のみで本文に発火条件がないコード、"
          "本文のみで登録表にないコードは、"
          "仕様不整合として修正する。",
          "義務", "肯定", "仕様保守"),
    537: (1923, "7.1.3",
          "警告であり出力は生成する。",
          "義務", "肯定", "実装（コンパイラ）"),
}
NEW_DUTIES = {i: v[4] for i, v in SIX.items()
              if v[3] == "義務"}

# D rationale groups for the 540 new pairs.
# COMP: same-mechanism two faces.
# PRIO: explicit priority / exception / scope carve-out.
# Pairs not listed are DIFF (different subject,
# condition, object, stage or action).
COMP = {
    # 172 x 184: must not auto-inherit across call/glyph
    # boundary; explicit statement in each context is
    # the positive face of the same rule.
    172: [184],
    # 534 x 505: must not freeze with registry/body
    # discrepancy; fixing the inconsistency is the
    # positive face.
    534: [505],
    # 537 x 507/508: runtime cap exceedance / truncation
    # must not be treated as normal completion; TH238
    # warning + output generation is the explicit
    # non-silent disposition, not a completion claim.
    537: [507, 508],
}
PRIO = {
    # 172: explicit unsafe(...) does not override
    # context prohibitions or scope limits:
    # 44 tape declaration inside unsafe, 82 unsafe
    # non-0/1 must not affect normal semantics, 187
    # name resolution at unsafe-flag positions, 304
    # static topology/when placement, 372 prep/fpgm/
    # top-level geometric prohibition, 376 composite
    # implicit contour access, 382/383 composite
    # selector/raw_pt/when/stab prohibition, 387 guard
    # omission must not propagate outside unsafe, 424
    # Safe clamp vs unsafe clamp omission delimitation.
    172: [44, 82, 187, 304, 372, 376, 382, 383, 387,
          424],
    # 534: fixing a registry/body mismatch must stay
    # within explicit carve-outs: 422/423 Modify must
    # not change reserved words/EBNF/diagnostic
    # priority, 467/468 existing code reference target
    # must not change, 503 TH114 is a reserved
    # unregistered code that must not be emitted (an
    # explicit exception, not a mismatch to "fix" by
    # registering/emitting it).
    534: [422, 423, 467, 468, 503],
    # 537: output generation on a TH238 warning is
    # delimited from prohibitions on generating output
    # in other conditions: 212 unknown stack effect
    # must be TH115, not continued generation; 233
    # must not silently output an over-canonical-limit
    # font (TH238 is an explicit warning about a
    # runtime estimate, not silent); 427/428 broken
    # font output; 491/492 partial output on failure;
    # 501 fatal error -> no output (warning-only vs
    # fatal is the explicit condition split); 514
    # broken/partial output for unsupported formats.
    537: [212, 233, 427, 428, 491, 492, 501, 514],
}
C_PAIRS = []
T_PAIRS = []
H_PAIRS = []
EXPECTED_GROUPS = {"COMP": 4, "PRIO": 23, "DIFF": 513}
EXPECTED_PER_PLAIN = {
    172: {"COMP": 1, "PRIO": 10, "DIFF": 169},
    534: {"COMP": 1, "PRIO": 5, "DIFF": 174},
    537: {"COMP": 2, "PRIO": 8, "DIFF": 170},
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


def group_of(idx, ci, comp=COMP, prio=PRIO):
    if ci in comp.get(idx, []):
        return "COMP"
    if ci in prio.get(idx, []):
        return "PRIO"
    return "DIFF"


def validate(pairs, comp=COMP, prio=PRIO,
             c_pairs=C_PAIRS, t_pairs=T_PAIRS,
             h_pairs=H_PAIRS, duties=NEW_DUTIES):
    assert set(duties) == {172, 534, 537}, duties
    assert set(duties.values()) == {"肯定"}, duties
    assert len(pairs) == 540, len(pairs)
    assert len(set(pairs)) == 540, "dup"
    pset = set(pairs)
    assert {i for i, _c in pairs} == set(duties)
    per_plain = collections.Counter(i for i, _c in pairs)
    assert per_plain == {172: 180, 534: 180, 537: 180}, \
        per_plain
    named = {}
    for name, data in (("COMP", comp), ("PRIO", prio)):
        lst = [(i, c) for i, cs in data.items()
               for c in cs]
        assert len(lst) == len(set(lst)), (name, "dup")
        assert set(lst) <= pset, (name, "outside pairs")
        named[name] = set(lst)
    for name, lst in (("C", c_pairs), ("T", t_pairs),
                      ("H", h_pairs)):
        assert len(lst) == len(set(lst)), (name, "dup")
        assert set(lst) <= pset, (name, "outside pairs")
        named[name] = set(lst)
    names = list(named)
    for x in range(len(names)):
        for y in range(x + 1, len(names)):
            assert not (named[names[x]] & named[names[y]]), \
                (names[x], names[y], "overlap")
    groups = collections.Counter(
        group_of(i, c, comp, prio) for i, c in pairs
        if (i, c) not in named["C"]
        and (i, c) not in named["T"]
        and (i, c) not in named["H"])
    assert {k: groups.get(k, 0)
            for k in EXPECTED_GROUPS} == EXPECTED_GROUPS, \
        groups
    for idx, exp in EXPECTED_PER_PLAIN.items():
        got = collections.Counter(
            group_of(i, c, comp, prio) for i, c in pairs
            if i == idx)
        assert {k: got.get(k, 0) for k in exp} == exp, \
            (idx, got)
    assert (sum(groups.values()) + len(c_pairs)
            + len(t_pairs) + len(h_pairs) == 540)
    return groups


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() \
        == SPEC_SHA256
    lines = spec.splitlines()
    cand = population(spec)
    _ch, _secs, clauses = ex.extract(spec)
    live = lambda c: not c["mention"] \
        and not c["historical"]  # noqa: E731
    must = [i for i, c in enumerate(clauses)
            if live(c) and c["modality"] == "must"]
    mustnot = [i for i, c in enumerate(clauses)
               if live(c) and c["modality"] == "mustNot"]

    # 1: population / live-clause denominators unchanged
    assert len(cand) == 554, len(cand)
    assert len(clauses) == 527, len(clauses)
    assert len(must) == 325 and len(mustnot) == 180
    checks += 1

    # 2: the 6 segments are exactly the compiler96
    # undecidable set (line / section / verbatim text)
    for idx, (ln, sec, seg, _cls, _pol, _bearer) \
            in SIX.items():
        assert cand[idx] == (ln, sec, seg), \
            (idx, cand[idx])
    assert collections.Counter(v[3] for v in SIX.values()) \
        == {"義務": 3, "定義": 2, "説明": 1}
    checks += 1

    # 3: context anchors for each classification basis
    # idx 4: design-principle list item in 1.1
    assert "Semantic Topology over Raw Index" in lines[22]
    assert "目的と設計思想" in lines[12]
    # idx 172: immediately after the MUST NOT
    # auto-inheritance clause on the same line
    assert "自動継承してはならない (MUST NOT)。" \
        "継承が必要な場合は、各文脈で明示する。" \
        in lines[528]
    # idx 227: same line defines S_h by the formula
    # whose tail fragment the segment is
    assert "正規サイズ上限は配置依存量として次で定める" \
        in lines[885]
    assert "上限は $S_h = S_{h0}" in lines[885]
    assert "適合実装の実ヘルパ長は $S_h$ 以下で" \
        "なければならない (MUST)" in lines[885]
    # idx 317: next sentence limits the target to S;
    # the save/restore acts are MUST at L1153
    assert "同項でいう対象は、本項で定めるシャドウ" \
        "対象集合 `S` の要素（大域同一性）に限る。" \
        in lines[1138]
    assert "保存しなければならない (MUST)" in lines[1152]
    assert "復元しなければならない (MUST)" in lines[1152]
    # idx 534: flanked by MUST consistency and MUST NOT
    # freeze-with-discrepancy on the same line
    assert "一致しなければならない (MUST)。" in lines[1778]
    assert "食い違いを残したまま凍結してはならない" \
        " (MUST NOT)" in lines[1778]
    # idx 537: TH238 row; body text says warning, not
    # fatal; general warning-only rule at L1755 and the
    # identical plain segments idx 311/524
    assert "`TH238`" in lines[1922]
    assert "警告であり致命診断ではない" in lines[1376]
    assert "警告のみの場合は出力を生成する。" \
        "致命的エラーがある場合は出力を生成しては" \
        "ならない (MUST NOT)。" in lines[1754]
    assert cand[311][2] == "警告のみの場合は出力を生成する。"
    assert cand[524][2] == "警告のみの場合は出力を生成する。"
    checks += 1

    # 4: newly arising opposing pairs = 3 affirmative
    # duties x live mustNot 180; non-duties add none;
    # the old worst case was 6 x 505 = 3030
    pairs = [(idx, ci) for idx in sorted(NEW_DUTIES)
             for ci in mustnot]
    assert len(pairs) == 540
    assert {ci for _i, ci in pairs} == set(mustnot)
    assert all(clauses[ci]["modality"] == "mustNot"
               for _i, ci in pairs)
    assert 6 * (len(must) + len(mustnot)) == 3030
    checks += 1

    # 5: adjudication coverage C0/T0/H0, D540 grouped
    groups = validate(pairs)
    assert C_PAIRS == [] and T_PAIRS == [] \
        and H_PAIRS == []
    assert {k: groups.get(k, 0)
            for k in EXPECTED_GROUPS} == EXPECTED_GROUPS
    checks += 1

    # 6: negative controls must be rejected
    def rejected(fn):
        try:
            fn()
        except AssertionError:
            return True
        return False

    bad_prio = {k: list(v) for k, v in PRIO.items()}
    bad_prio[172].append(9999)          # outside pairs
    overlap = {k: list(v) for k, v in COMP.items()}
    overlap[172].append(44)             # COMP/PRIO overlap
    shrunk = {k: list(v) for k, v in COMP.items()}
    shrunk[537].remove(507)             # group count breaks
    extra = {k: list(v) for k, v in PRIO.items()}
    extra[534].append(0)                # group count breaks
    for fn in (
            lambda: validate(pairs[:-1]),
            lambda: validate(pairs[:-1] + [pairs[0]]),
            lambda: validate(pairs, prio=bad_prio),
            lambda: validate(pairs, comp=overlap),
            lambda: validate(pairs, comp=shrunk),
            lambda: validate(pairs, prio=extra),
            lambda: validate(pairs, c_pairs=[(172, 184)]),
            lambda: validate(
                pairs, duties={172: "肯定", 534: "肯定",
                               537: "肯定", 4: "肯定"}),
            lambda: validate(
                pairs, duties={172: "禁止的", 534: "肯定",
                               537: "肯定"}),
    ):
        assert rejected(fn)
    checks += 1

    print(f"PASS {checks} checks: 6 undecidable "
          f"classified (duty 3 / definition 2 / "
          f"explanation 1), 540 new pairs adjudicated "
          f"C0/T0/D540/H0 "
          f"(COMP{groups['COMP']}/PRIO{groups['PRIO']}/"
          f"DIFF{groups['DIFF']})")


if __name__ == "__main__":
    main()
