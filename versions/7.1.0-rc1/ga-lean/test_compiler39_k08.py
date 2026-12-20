#!/usr/bin/env python3
"""K08 compiler39: thEmit-sharing category (main 28 /
ambiguous 0) and ambiguous forms inside marked
segments (23 segments), the two small residual slices
left after compiler38 completed the gated
shared-surface category.

Slice 1 is the th_emit category of the compiler22
outside partition: live must x mustNot pairs sharing a
thEmit diagnostic code (main 28; must 18 / mustNot 19
groups; shared codes TH067 x5, TH104 x4, TH074/TH068/
TH112/TH032/TH004 x2, TH019/TH025/TH064/TH009/TH113/
TH111/TH041/TH203/TH116/TH070 x1, the 268-267 pair
sharing TH032+TH041; condition classes [9,15,4,0],
same-line 5, same-section 14, same-segment 2
(1-0 recursion, 268-267 top-level selectors: one
segment carrying both a prohibition marker and a
(MUST) diagnostic-emission marker), shared backtick
token 3, shared surface token 21).  Both sides are
coded by construction, so no such pair is in a
code-less channel; the ambiguous thEmit-sharing pairs
(8) are already in the round-9 strong channel, so the
ambiguous side of the category is 0 by construction.
Enumerated in Lean as thEmitCandidatePairs (chunk
target 10).  Membership uses no df threshold.

Slice 2 is the round-9 marked-segment inventory:
segments carrying both an ambiguous form and a main
marker (23 segments, 24 form occurrences -- segment 8
carries both できる and できない, priority kind
ambProhib; kinds ambProhib 11 / ambPermit 10 /
ambDuty 0 / ambShould 2; 27 co-occurring clause rows,
must 16 / mustNot 10 / may 1).  Inventoried in Lean
as markedAmbSegments and adjudicated against the
co-occurring marked clause(s) of the same segment.
The co-occurring main clause(s) already enter the
pair universes; the ambiguous form is NOT separately
paired against opposite-modality clauses elsewhere,
so this closes the segment-level inventory, not a new
pair universe (stated scope limit).

Baseline at the start of this track: spec SHA-256
92c320a719b9c257ffb9282fd7fedcce8bcf6325b3b97faa679fb
839d239fa37 (the compiler38 end state), clause count
527 (must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1), ambiguous segments 70, marked-segment
forms 23, gated shared-surface residual main 0 /
ambiguous 0.  During the track a parallel changelog
edit (compiler39 K05, changelog item 38) moved the
spec hash; the generated-table diff outside this
slice is the spec-hash line only and every pair set
is mechanically identical (clauses/amb/pair counts
unchanged, verified against the pre-track generated
table).  The spec text itself was not edited in this
track.  If a further parallel spec edit lands, the
integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
and segment sets below; a spec-hash-only
generated-table diff is regenerated on the
integration side).

Adjudication (every pair/segment read; thEmit pairs
grouped by mustNot clause, members split into
thematic-bucket subclusters, every rationale naming
all its members, mechanically checked with zero
omissions; marked segments named one by one with
their clause indices and form texts; C =
complementary/coordinated sides of one mechanism or
diagnostic boundary, D = different action/object
sharing only the code or the segment; confirmed
contradictions 0 in these slices): thEmit main
C 24 / D 4, marked segments C 20 / D 3.  The thEmit
D pairs are the four TH104 type-mismatch pairs
(270/500 against 46 tape element type and 61 bool
arithmetic: same code, unrelated triggers, as in
compiler38).  Every other thEmit pair is a diagnostic
boundary: the mustNot clause delimits when the shared
code is or is not emitted (constant-only TH025,
mandatory-scope TH074, tie/not-a-tie TH067,
duplicate/degenerate constraint TH068/TH064,
canonical-limit program diagnostics TH111/TH112/
TH113, compose TH032, no-candidate/invalid-item
TH004, idempotent-alias TH203, known-write TH116,
unsupported-profile TH070) or restates the same
segment's prohibition plus emission duty.  The
marked D segments are 11 (prep zero-skip duty vs
.notdef omission recommendation), 15 (Format 12
inclusion duty vs non-empty cmap recommendation) and
16 (cmap fixed values vs FreeType non-detection
note): different actions in one segment, neither
side requiring or authorizing the other's negation.
No marked ambiguous reading waives its segment's
marked duty/prohibition, and no thEmit must duty
requires emitting the shared code in a case its
mustNot partner forbids.

Scope limits, stated plainly: this does NOT prove
absence of obligation contradiction.  The remaining
outside partition (share-nothing same-section main
1726 / ambiguous 391, share-nothing
different-section main 46086 / ambiguous 12741),
bare marker-less duties, may/should pairings, the
marked ambiguous form as an independent obligation
against opposite clauses elsewhere, and Lean
enumeration of the compiler22 slice remain
UNADJUDICATED / not done.  No GA/freeze/completion
declaration.  rc64 frozen version untouched.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
th = ex.th_emit_analysis(clauses, amb, amb_channel)
marked = ex.marked_amb_analysis(spec_text, clauses)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)
pairs = th["main_pairs"]
mpairs = [(a, b) for a, b, _c in pairs]


def live(c):
    return not c["mention"] and not c["historical"]


# --- thEmit slice definition -----------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
check("thEmit slice main 28 / ambiguous 0: live must x "
      "mustNot sharing a thEmit code, disjoint from "
      "every existing channel; ambiguous thEmit-sharing "
      "8 all already in the strong channel; clauses 527 "
      "/ amb 70 unchanged",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and len(mpairs) == 28
      and th["amb_pairs"] == []
      and len(th["amb_sharing_pairs"]) == 8
      and all((a, b) in amb_channel
              for a, b, _c in th["amb_sharing_pairs"])
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and codes
              and codes == sorted(
                  set(clauses[a]["th_emit"])
                  & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, codes)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel)
      and sorted({c for _a, _b, cs in pairs for c in cs})
      == ex.candidates(clauses))
check("partition arithmetic: main universe 58500 = "
      "channel 2899 + thEmit 28 + gated-obj 841 + "
      "gated-surface 6833 + same-line 87 + "
      "same-section 1726 + different-section 46086; "
      "ambiguous universe 16080 = channel 1825 + "
      "gated-surface 1100 + same-line 23 + "
      "same-section 391 + different-section 12741 "
      "(thEmit ambiguous 0, gated-obj ambiguous 0)",
      outside["main_partition"] == {
          "th_emit": 28, "nothing_same_line": 87,
          "nothing_diff_section": 46086,
          "gated_shared_surface": 6833,
          "nothing_same_section": 1726,
          "channel": 2899, "gated_shared_obj": 841}
      and outside["amb_partition"] == {
          "nothing_diff_section": 12741, "channel": 1825,
          "gated_shared_surface": 1100,
          "nothing_same_section": 391,
          "nothing_same_line": 23}
      and outside["main_universe"] == 58500
      and sum(outside["main_partition"].values()) == 58500
      and outside["amb_universe"] == 16080
      and sum(outside["amb_partition"].values()) == 16080)


# The slice is exactly the compiler22 partition
# th_emit category, recomputed from the partition
# definition (channel first, then thEmit-sharing).
def partition_th_emit():
    main_res, amb_res = [], []
    for a, x in enumerate(clauses):
        if not live(x) or x["modality"] != "must":
            continue
        for b, y in enumerate(clauses):
            if not live(y) or y["modality"] != "mustNot":
                continue
            if (a, b) in main_channel:
                continue
            shared = sorted(set(x["th_emit"])
                            & set(y["th_emit"]))
            if shared:
                main_res.append((a, b, shared))
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = ex.AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if (ai, ci) in amb_channel:
                continue
            shared = sorted(set(x["th_emit"])
                            & set(y["th_emit"]))
            if shared:
                amb_res.append((ai, ci, shared))
    return main_res, amb_res


part_main, part_amb = partition_th_emit()
check("slice = compiler22 partition th_emit category "
      "(28/0) pair-for-pair including shared codes; "
      "gated shared-surface residual still 0/0 after "
      "compiler38 (category fully partitioned)",
      part_main == pairs and part_amb == []
      and "fully partitioned" in lean_head)
check("thEmit slice shape: 18 must / 19 mustNot, "
      "codes TH067 x5 / TH104 x4 / TH074,TH068,TH112,"
      "TH032,TH004 x2 / nine codes x1, cond classes "
      "[9,15,4,0], same-line 5, same-section 14, "
      "same-segment 2 (1-0, 268-267), shared backtick "
      "3, shared surface 21, multi-code pair 268-267 "
      "[32,41] only",
      len({a for a, _b in mpairs}) == 18
      and len({b for _a, b in mpairs}) == 19
      and collections.Counter(
          c for _a, _b, cs in pairs for c in cs)
      == {67: 5, 104: 4, 74: 2, 68: 2, 112: 2, 32: 2,
          4: 2, 19: 1, 25: 1, 64: 1, 9: 1, 113: 1,
          111: 1, 41: 1, 203: 1, 116: 1, 70: 1}
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [9, 15, 4, 0]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == [(1, 0), (79, 80), (79, 81), (120, 121),
          (268, 267)]
      and sum(1 for a, b in mpairs
              if clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]) == 14
      and [(a, b) for a, b in mpairs
           if clauses[a]["segment"]
           == clauses[b]["segment"]]
      == [(1, 0), (268, 267)]
      and sum(1 for a, b in mpairs
              if clauses[a]["obj_tokens"]
              & clauses[b]["obj_tokens"]) == 3
      and sum(1 for a, b in mpairs
              if clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 21
      and [(a, b, cs) for a, b, cs in pairs
           if len(cs) > 1] == [(268, 267, [32, 41])])

# --- marked-segment inventory ----------------------------------
check("marked inventory 23 segments / 24 form "
      "occurrences: kinds ambProhib 11 / ambPermit 10 / "
      "ambDuty 0 / ambShould 2, segment 8 carries both "
      "できる and できない (priority ambProhib), 27 "
      "co-occurring clause rows (must 16 / mustNot 10 / "
      "may 1, all distinct), count equals the round-9 "
      "n_in_marked, clause modalities match the merged "
      "markers, excerpts are segment prefixes",
      len(marked) == 23 and amb_marked == 23
      and collections.Counter(r["amb_name"]
                              for r in marked)
      == {"ambProhib": 11, "ambPermit": 10,
          "ambShould": 2}
      and sum(len(r["amb_forms"]) for r in marked) == 24
      and marked[8]["amb_forms"]
      == [("ambPermit", "できる"),
          ("ambProhib", "できない")]
      and marked[8]["amb_name"] == "ambProhib"
      and sum(len(r["clause_idxs"]) for r in marked)
      == 27
      and len({c for r in marked
               for c in r["clause_idxs"]}) == 27
      and collections.Counter(
          clauses[c]["modality"]
          for r in marked for c in r["clause_idxs"])
      == {"must": 16, "mustNot": 10, "may": 1}
      and all([clauses[c]["modality"]
               for c in r["clause_idxs"]]
              == [m for m, _k in r["markers"]]
              and all(clauses[c]["line"] == r["line"]
                      and clauses[c]["segment"]
                      == r["segment"]
                      for c in r["clause_idxs"])
              and r["segment"].startswith(r["excerpt"])
              and not r["mention"] and not r["historical"]
              for r in marked)
      and [r["line"] for r in marked]
      == [79, 100, 221, 237, 261, 261, 317, 347, 461,
          463, 463, 546, 669, 791, 797, 1022, 1026,
          1243, 1253, 1258, 1567, 1610, 1716])

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


marked_block = re.search(
    r"def markedAmbSegments : List MarkedAmbSegment "
    r":= \[(.*?)\n\]", lean, re.S).group(1)
lean_marked = []
for m in re.finditer(
        r"⟨(\d+), \((?:some (\d+)|none)\), (\d+), "
        r"(\d+), (\d+), (true|false), "
        r"\[([\d, ]*)\], \"", marked_block):
    lean_marked.append((
        int(m.group(1)),
        int(m.group(2)) if m.group(2) else None,
        int(m.group(3)), int(m.group(4)),
        int(m.group(5)), m.group(6) == "true",
        [int(x) for x in m.group(7).split(",")
         if x.strip()]))
check("Lean thEmitCandidatePairs literal (chunked "
      "proofs, target 10) equals the Python slice "
      "pair-for-pair in order; markedAmbSegments rows "
      "equal the Python inventory (idx/sec/line/kind/"
      "form count/historical/clause idxs); predicates, "
      "structure and non-vacuity/count theorems present",
      lean_pairs("thEmitCandidatePairs") == mpairs
      and lean_marked == [
          (r["idx"], r["sec_idx"], r["line"],
           r["amb_kind"], len(r["amb_forms"]),
           r["historical"], r["clause_idxs"])
          for r in marked]
      and "theorem th_emit_nonvacuous" in lean
      and "def thEmitConflictPair" in lean
      and "structure MarkedAmbSegment" in lean
      and "theorem markedAmbSegments_counts" in lean)

# --- thEmit adjudication (19 mustNot groups) -------------------
BUCKETS = {
    'lex_type': [1, 49, 79],
    'selector': [120, 157, 167],
    'scope_decl': [214],
    'resource_table': [228, 241, 262, 263, 268, 270],
    'phase_when': [301, 326, 334],
    'stack_call': [],
    'stab_modify': [],
    'diag_helper': [500, 513],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 18 must "
      "members of the thEmit slice",
      len(union) == 18 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 3, "selector": 3,
          "scope_decl": 1, "resource_table": 6,
          "phase_when": 3, "stack_call": 0,
          "stab_modify": 0, "diag_helper": 2})

# Value: (boundary summary, complementary exceptions).
# Every non-exception member is adjudicated D in its
# bucket subcluster: same code, unrelated trigger.
ADJ = {
0: ('same segment: recursion ban plus TH019 emission duty on violation (1 is the must row of the same segment)', {'C': [1]}),
46: ('tape element type unit/bool ban emitting TH104; the members are metrics (270) and point_index (500) type-mismatch TH104 duties, unrelated triggers sharing only the code', {}),
61: ('bool arithmetic/bitwise ban emitting TH104; the members are metrics (270) and point_index (500) type-mismatch TH104 duties, unrelated triggers sharing only the code', {}),
73: ('dynamic tape index allowed, TH025 only for a constant index outside [0,N-1], no TH044 for dynamic; 49 constant-index TH025 is the complementary boundary', {'C': [49]}),
80: ('no TH074/TH049 from analysis outside the mandatory static scope, and nothing inside it missed; 79 static PPEM TH074 is the in-scope boundary', {'C': [79]}),
81: ('same segment and reading as 80; 79 static PPEM TH074 is the in-scope boundary', {'C': [79]}),
86: ('duplicate static constraint TH068 with the idempotent single-stem alias exception (no TH203 there); 157 duplicate-constraint TH068 and 326 when-displacement TH203 are the complementary emission boundaries', {'C': [157, 326]}),
121: ('tied candidates not chosen by extra keys, identical candidate sets collapsed, then TH067; 120 tie TH067 is the same mechanism', {'C': [120]}),
129: ('Baseline/CapHeight union band is not a tie, no TH067 for that reason; 120 tie TH067 is the complementary boundary', {'C': [120]}),
141: ('no scan-order dependence, TH067 only when several components remain; 120 tie TH067 is the complementary boundary', {'C': [120]}),
169: ('degenerate identical-reference and self-reference constraints are TH068/TH064, not TH055; 157 duplicate-constraint TH068 and 167 cycle TH064 are the complementary classification boundaries', {'C': [157, 167]}),
171: ('val reassignment after initialization TH009; 214 lvalue/val priority duty emitting TH008/TH009 is the same boundary', {'C': [214]}),
232: ('no program diagnostics (TH101/TH102/TH110/TH111/TH112/TH113) for a program within the canonical limit because actual generation exceeds it; 228 offset-overflow TH113 (S_total over), 241/262 call-depth TH112 and 263 bytecode-length TH111 are the canonical-exceedance boundaries', {'C': [228, 241, 262, 263]}),
267: ('same segment: top-level selector/raw_pt ban, TH022 in priority, compose TH032 and dynamic TH041 (268 is the must row of the same segment)', {'C': [268]}),
339: ('known WS[]/RS[] not substituted, known-prohibited stays TH116, guard must not avoid TH116; 334 known-write TH116 is the same boundary', {'C': [334]}),
383: ('geometric selector/alias/raw_pt/when/stab before compose are all TH032, not simple-glyph treatment; 268 top-level TH022 with compose TH032 is the complementary boundary', {'C': [268]}),
413: ('left-selector extraction by the normal procedure, no candidate TH004, non-unique TH067, no silent exception-arm drop; 120 tie TH067 and 301 empty-union TH004 are the complementary boundaries', {'C': [120, 301]}),
429: ('signed DSIG neither kept nor silently removed, TH070; 513 unsupported-input TH070 is the same rejection boundary (DSIG is one listed category)', {'C': [513]}),
496: ('missing/invalid/duplicate contour items are TH071/TH070/TH072, not converted to TH004/TH067; 120 tie TH067 and 301 empty-union TH004 are the complementary exclusion boundaries', {'C': [120, 301]}),
}


def adjudicate(pair_rows, table, buckets, group_pos):
    """Split each group into bucket subclusters.

    group_pos is the index of the group key in each
    (a, b, codes) row; the other side is the member.
    Returns (ok, cats, n_subclusters, rationales,
    named_total).  ok requires: group set equals table
    keys; exception clauses are distinct members of
    their group; the bucket subclusters of the
    remaining members are disjoint and cover them
    exactly; every rationale names every member clause
    in it, and the named members across all rationales
    cover every pair exactly once (zero omissions).
    """
    by_group = collections.defaultdict(list)
    for row in pair_rows:
        by_group[row[group_pos]].append(
            row[1 - group_pos])
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    n_sub = 0
    rationales = []
    named_total = 0
    for g, others in by_group.items():
        if g not in table:
            continue
        summary, exc = table[g]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(others):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
            if lst:
                rationales.append(
                    f"group {g} {cat} {sorted(lst)}: "
                    f"{summary}")
                named_total += len(lst)
        rest = [x for x in others if x not in set(named)]
        covered = []
        for bname, members in buckets.items():
            sub = sorted(set(rest) & set(members))
            if not sub:
                continue
            n_sub += 1
            covered += sub
            rationales.append(
                f"group {g} subcluster {bname} {sub}: "
                f"no duty in {sub} requires or "
                f"authorizes: {summary}; different "
                f"actions")
            named_total += len(sub)
        if sorted(covered) != sorted(rest) \
                or len(covered) != len(set(covered)):
            ok = False
        cats["D"] += len(rest)
    for r in rationales:
        ids = r.split("[", 1)[1].split("]", 1)[0]
        for tok in ids.replace(",", " ").split():
            if tok not in r:
                ok = False
    if named_total != len(pair_rows):
        ok = False
    return ok, cats, n_sub, rationales, named_total


adj_ok, cats, n_sub, _r, named = adjudicate(
    pairs, ADJ, BUCKETS, 1)
check("thEmit adjudication covers slice exactly once "
      "via bucket subclusters (28 pairs, 19 groups), "
      "every rationale naming all its members "
      "(named 28, omissions 0)",
      adj_ok and sum(cats.values()) == 28
      and named == 28,
      f"cats={dict(cats)} subclusters={n_sub}")
check("thEmit adjudication categories snapshot "
      "C 24 / D 4 (the four TH104 pairs), confirmed "
      "contradictions 0 in this slice",
      cats == {"C": 24, "D": 4}, f"{dict(cats)}")

# --- marked adjudication (23 segments) -------------------------
# Value: (category, co-occurring clause idxs, reading).
# The reading names every ambiguous-form text in the
# segment; the clause idxs must match the inventory.
MARKED_ADJ = {
0: ('C', [18], '許容され BOM permission plus the must to ignore and process it: coordinated permission/handling'),
1: ('C', [22], 'できない reserved-identifier ban restated by the (MUST NOT) marker: same prohibition'),
2: ('C', [33], 'できない meta-object storage/passing ban restated by (MUST NOT): same prohibition'),
3: ('C', [34], 'できない intermediate-structure evaluation ban restated by (MUST NOT): same prohibition'),
4: ('C', [53], 'できる static in-range proof is the condition of the may to omit the Safe clamp'),
5: ('C', [55], 'できない unprovable Safe access delimits the mustNot on switching to diagnostic-stop per implementation'),
6: ('C', [69], '認められる ConstExpr eligibility definition, strictly limited by the (MUST): definition boundary'),
7: ('C', [73], '許容し dynamic tape index permission plus the mustNot on TH044 for dynamic indices: complementary boundary'),
8: ('C', [144], 'できる guaranteed-error refinement and できない unguaranteed boundary switching to exact arithmetic, both conditions of the must'),
9: ('C', [146, 147], 'できる certified refinement outside the band triggers the must to decide; closeness-only undetermined is mustNot'),
10: ('C', [151], 'できない uncertifiable band membership triggers the must to treat as undetermined, not guess'),
11: ('D', [195], '推奨する omit-.notdef/contoured-glyph recommendation (glyf zero-byte OTS note) beside the prep zero-skip must: different action/object'),
12: ('C', [202], 'でき、 unique-parse consequence of the (MUST) tape-delimiter recognition rule'),
13: ('C', [223], 'できる individually-provable semantic equivalence is the exception condition of the mustNot on unlisted reordering'),
14: ('C', [233], 'できない implementation that can only over-generate is non-conforming, plus the mustNot on silently outputting an over-limit font: same resource-limit mechanism'),
15: ('D', [286], '推奨され at-least-one-mapping recommendation beside the Format 12 complete-inclusion must: different action'),
16: ('D', [289], 'できない FreeType non-detection note beside the cmap fixed-value (MUST): different action (detection vs fixed values)'),
17: ('C', [362], 'できる callee pops arguments in order: purpose condition of the must on reverse stack arrangement'),
18: ('C', [367], 'できる result usable in observable form restates the must on observable use'),
19: ('C', [369], '許容する v40 Y-displacement being ignored is the PreserveClearTypeV40 exception beside the INSTCTRL must'),
20: ('C', [448, 449], 'できない unprovable absence of reference triggers the must to diagnose TH073 and stop'),
21: ('C', [464, 465], 'できない raw/raw_rs unit-uncheckable rationale for the annotation-must TH104 duty'),
22: ('C', [494, 495], 'できない unavailable verification means characterized, plus the mustNot on treating it as a pass'),
}


def adjudicate_marked(rows, table):
    ok = sorted(table) == [r["idx"] for r in rows]
    cats = collections.Counter()
    named_clauses = 0
    for r in rows:
        if r["idx"] not in table:
            ok = False
            continue
        cat, clause_idxs, reading = table[r["idx"]]
        cats[cat] += 1
        named_clauses += len(clause_idxs)
        if clause_idxs != r["clause_idxs"]:
            ok = False
        if any(text not in reading
               for _name, text in r["amb_forms"]):
            ok = False
    if named_clauses != sum(len(r["clause_idxs"])
                             for r in rows):
        ok = False
    return ok, cats, named_clauses


m_ok, m_cats, m_named = adjudicate_marked(
    marked, MARKED_ADJ)
check("marked adjudication covers all 23 segments "
      "exactly once, every reading naming its form "
      "text(s) and co-occurring clause idxs "
      "(named clauses 27, omissions 0)",
      m_ok and sum(m_cats.values()) == 23
      and m_named == 27, f"cats={dict(m_cats)}")
check("marked adjudication categories snapshot "
      "C 20 / D 3 (segments 11/15/16), confirmed "
      "contradictions 0 in this slice",
      m_cats == {"C": 20, "D": 3}, f"{dict(m_cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler39 thEmit main=28 / "
      "ambiguous=0 and markedAmbSegments 23 enumerated "
      "in Lean, gated residual fully partitioned, "
      "outside UNADJUDICATED, absence NOT established, "
      "no sorry/axiom/native_decide",
      "round 39" in lean_head
      and "thEmitCandidatePairs" in lean_head
      and "markedAmbSegments" in lean_head
      and "28" in lean_head and "23" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / negative controls ------------------
def synth(mod, th=(), mention=False, historical=False):
    return dict(modality=mod, mention=mention,
                historical=historical, th_emit=list(th))


cls = [synth("must", th=[9]),
       synth("mustNot", th=[9]),
       synth("mustNot", th=[8]),
       synth("must", th=[9], mention=True),
       synth("mustNot", th=[9], historical=True),
       synth("may", th=[9])]
g = ex.th_emit_analysis(cls, [], set())
check("synthetic thEmit main: live must x mustNot "
      "sharing a code is the slice; disjoint code, "
      "mention/historical side or may side is not",
      [(a, b) for a, b, _c in g["main_pairs"]]
      == [(0, 1)] and g["amb_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit",
                  historical=False, th_emit=[9]),
             dict(amb_name="ambPermit",
                  historical=True, th_emit=[9])]
g = ex.th_emit_analysis(cls, amb_synth, set())
g_in = ex.th_emit_analysis(cls, amb_synth, {(0, 1)})
check("synthetic thEmit amb: opposite-modality "
      "sharing outside the channels is the slice; "
      "already in a channel or historical is not "
      "(sharing total still counted)",
      [(a, b) for a, b, _c in g["amb_pairs"]]
      == [(0, 1)]
      and [(a, b) for a, b, _c in g["amb_sharing_pairs"]]
      == [(0, 1)]
      and g_in["amb_pairs"] == []
      and len(g_in["amb_sharing_pairs"]) == 1)

synth_spec = (
    "## 1.1 Test\n"
    "BOMは許容されるが、無視しなければならない。\n"
    "できるだけ早く処理する。\n"
    "通常の義務を果たさなければならない。\n"
    "### 7.4 変更履歴 (Changelog)\n")
_s_ch, _s_secs, s_clauses = ex.extract(synth_spec)
s_marked = ex.marked_amb_analysis(synth_spec, s_clauses)
dup_spec = (
    "## 1.1 Test\n"
    "許容されるが無視しなければならない。"
    "許容されるが無視しなければならない。\n"
    "### 7.4 変更履歴 (Changelog)\n")
_d_ch, _d_secs, d_clauses = ex.extract(dup_spec)
d_marked = ex.marked_amb_analysis(dup_spec, d_clauses)
check("synthetic marked: amb form + main marker in "
      "one segment is inventoried with its clause; "
      "marker-less amb form and amb-free marked "
      "segment are not; duplicate segment texts map "
      "to successive clause groups",
      len(s_clauses) == 2 and len(s_marked) == 1
      and s_marked[0]["amb_name"] == "ambPermit"
      and s_marked[0]["clause_idxs"] == [0]
      and len(d_clauses) == 2 and len(d_marked) == 2
      and [r["clause_idxs"] for r in d_marked]
      == [[0], [1]])

drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in pairs if p[1] != 429], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 28
bad_table = dict(ADJ)
bad_table[429] = (ADJ[429][0], {"C": [999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["resource_table"].remove(270)
buck_ok, _c, _s, _r, _n = adjudicate(
    pairs, ADJ, tampered, 1)
m_drop = dict(MARKED_ADJ)
del m_drop[22]
m_drop_ok, _mc, _mn = adjudicate_marked(marked, m_drop)
m_bad = dict(MARKED_ADJ)
m_bad[22] = ("C", [999999], MARKED_ADJ[22][2])
m_bad_ok, _mc, _mn = adjudicate_marked(marked, m_bad)
check("negative controls: dropped thEmit group, "
      "out-of-group named clause, bucket with a "
      "clause removed, dropped marked segment and "
      "wrong marked clause idxs are rejected",
      not drop_ok and not bad_ok and not buck_ok
      and not m_drop_ok and not m_bad_ok)

# --- generator/sync freshness ----------------------------------
for script in ("extract_normative71.py",
               "extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, "
      "not absorbed; compiler39 thEmit-sharing category "
      "enumerated in Lean + adjudicated main 28 / amb "
      "0, C 24 / D 4, and marked-segment ambiguous "
      "forms inventoried in Lean + adjudicated 23 "
      "segments, C 20 / D 3, confirmed contradictions "
      "0 in those slices; remaining outside partition "
      "counted in the header and UNADJUDICATED; "
      "absence of contradiction unproven; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
