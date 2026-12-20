#!/usr/bin/env python3
"""K08 compiler35: gated-surface df > 54 band tier,
must-side token-less sub-tier (main 539 / amb 0).

Compiler34 adjudicated the both-backticked sub-tier
of the df > 54 band tier, leaving the gated
shared-surface residual main 2275 / ambiguous 99
sharing no df 2..54 dictionary token and not
both-backticked sharing a df > 54 token: the
token-less-side case-word remainder main 1554 /
ambiguous 0 plus the eligible-df 0..1 layer main
721 / ambiguous 99 (the only dictionary token above
54 is J:場合, df 68).  Compiler35 adjudicates the
must-side token-less sub-tier of that remainder:
pairs sharing a df > 54 surface token (on the
current spec the single token J:場合), sharing no
df 2..54 surface token, no backtick token and no
thEmit code, dropped by candidate generation on its
gates, with the MUST side token-less (the mustNot
side backticked or token-less) and at least one
coded side -- main 539 (live must x mustNot),
ambiguous 0 (no ambiguous list: the ambiguous
case-word pairs were already exhausted by the
compiler34 both-backticked sub-tier, and an
ambiguous token-less-side pair is the ambiguous
overflow channel).  Alternatives measured on the
compiler34 residual: the whole token-less-side case
remainder is main 1554 (must backticked / mustNot
token-less 1015 with 80 must / 19 mustNot members,
must token-less / mustNot backticked 182, both
token-less 357; coded must-only 665 / mustNot-only
432 / both coded 457), and the eligible-df 0..1
layer is main 721 / ambiguous 99 (df 0 only 671/74,
the rest 50/25; a general enumeration still needs
the full df 0..1 surface dictionary -- 1981 such
tokens occur in clauses/segments -- and a new row
field, a representation change whose large-mask
decide cost lands on a Lean compile that did not
complete within 25 minutes at compiler34).  This
sub-tier is mask-only (the existing surfaceBand7Mask
plus the objTokenCount and thEmit/thMention gates
already in the rows), follows the compiler32/34
token-less-gate split one level further, and its
adjudication load is 32 must members / 29 mustNot
groups for 539 pairs, close to the established
one-round scale.  The generator enumerates the
slice in Lean as
gatedBand7MustTokenlessSurfaceCandidatePairs (main
only, separate list, candidate generation unchanged;
membership is df-boundary dependent at the lower
band edge only, df 54 -> 55 entering, the band
having no upper edge).  The remaining gated
residual (main 1736 / ambiguous 99) is then exactly
the pairs sharing no df 2..54 dictionary token and
neither both-backticked nor must-side token-less
sharing a df > 54 token: the must-backticked /
mustNot-token-less case remainder main 1015 /
ambiguous 0 plus the eligible-df 0..1 layer main
721 / ambiguous 99.

Baseline at the start of this track: spec SHA-256
f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf9
61ef981f07233 (the compiler34 end state), clause
count 527 (must 326 / mustNot 182 / may 12 /
should 6 / shouldNot 1), ambiguous segments 70
(ambProhib 24 / ambPermit 34 / ambDuty 5 /
ambShould 7), marked-segment ambiguous forms 23,
gated shared-surface category main 6833 /
ambiguous 1100.  The spec text itself was not
edited in this track; a parallel K05 spec edit
landed during the round (spec SHA-256
15f3281d36f97b60ea53cfe58f6db113bde6eee6f6958c8902
5b1290e170f5dd) and clause count 527, ambiguous
segments 70, marked-segment forms 23 and this
slice's pair set were mechanically identical
before and after it (new 0 / gone 0, order
included, against the Lean pair literal generated
before the edit), so no re-adjudication was
needed; the generated tables were regenerated and
synced.  If a further parallel spec edit lands,
the integrator must re-check pair-set movement
mechanically before merging (this test pins the
pair set above).

Adjudication (every pair read via group splitting:
the 32 main must members in 7 thematic buckets by
clause range, each of the 29 mustNot groups split
into bucket subclusters; every subcluster and
exception rationale naming all its members,
mechanically checked with zero omissions; C =
complementary/coordinated sides of one mechanism,
D = different action/object sharing only the
df > 54 band token J:場合; confirmed contradictions
0 in this slice): main C 54 / D 485, ambiguous
0 pairs.  The C pairs are the selector-extraction
boundary (88/93 candidate-edge and duplicate-vertex
closure, 133/144/146/151 exact-judgment and
undetermined handling, 161 inclined-edge same-rule
extraction against 121 tie handling and 141
scan-order independence, 88/93/133/144/146/151
against 123/124 TH067 non-trigger for used-member
agreement and 413 left-hand selector
TH004/TH067; 148/510 TH067 ambiguity stop against
97 candidate truncation, 134 float-approximation
conclusion ban and 496 missing-contour diagnostic
classification, 510 also against 123/124), the
arithmetic-guard boundary (390 Safe-mode shift guard
and 394 division-by-+-1 early return against 212
TH115 unknown-effect continuation ban), the cycle
boundary (167 TH064 circular interpolation against
357 multiple-cycle order stability), the
diagnostic boundary (513 TH070 unsupported profile
against 496), the fatal-error boundary (157/167/
276/448/449/498/510/513 error-stop duties against
501 no output on fatal error) and the TH073
boundary (448/449 unprovable-reference TH073 stop
against 507 prep/glyf error result is not normal
completion).  Spot-checked tension points, all D:
the same-mechanism counterparts 157 TH068 stop
against 86 duplicate-constraint TH068/TH203 and 300
TH068-over-TH002 priority, 148/510 TH067 stop
against 121/141/413/497, 88/93 candidate definition
against 97 truncation, 133/146 float-exactness
against 134/147 (identical segments), 316
PreserveNativeOutlines against 318, 164/307 SHP
batch splitting against 163/306, 179 void implicit
return against 178 and 293 isFixedPitch
zero-advance against 272 are not in this slice
(shared thEmit TH068, shared df 2..54 tokens, or
shared backtick tokens -- earlier channels/tiers);
498 contour-index TH044 priority against 73
tape-index TH044 ban and 50 dynamic-index adjacent
access are other index domains; 510 TH067 when
selection changes the result and 123/124 no TH067
when used members agree are disjoint conditions,
not a contradiction; 148 TH067 for undetermined
pairs and 496 no TH067 for missing/invalid/
duplicate contour items are different triggers;
fatal-error duties against 491/492 failure
atomicity do not authorize partial output (the
atomicity mechanism is separate, as in earlier
rounds); 77 UPEM division overflow prevention is
not the TH115 unknown-effect handling of 212;
516 arithmetic-reference consistency and 523
resolution conversion do not authorize the bans
they pair with.  No member duty requires or
authorizes the forbidden action of its group.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 1736 /
ambiguous 99: must-backticked / mustNot-token-less
case remainder main 1015 / ambiguous 0 and
eligible-df 0..1 layer main 721 / ambiguous 99;
share-nothing same-section main 1726 / ambiguous
391, share-nothing different-section main 46086 /
ambiguous 12741; thEmit-sharing main 28 as a
category), bare marker-less duties, ambiguous forms
inside marked segments (23), may/should pairings
and Lean enumeration of the compiler22 slice remain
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
_ch, _secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
gated = ex.gated_surface_analysis(clauses, amb, analysis)
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
amb_covered = amb_channel | {
    (a, b) for a, b, _t in gated["amb_pairs"]}
gated_coded = ex.gated_coded_surface_analysis(
    clauses, amb, analysis, amb_covered)
gated_band = ex.gated_band_surface_analysis(
    clauses, amb, analysis)
gated_band2 = ex.gated_band2_surface_analysis(
    clauses, amb, analysis)
gated_band3 = ex.gated_band3_surface_analysis(
    clauses, amb, analysis)
gated_band4 = ex.gated_band4_surface_analysis(
    clauses, amb, analysis)
gated_band5 = ex.gated_band5_surface_analysis(
    clauses, amb, analysis)
gated_band6 = ex.gated_band6_surface_analysis(
    clauses, amb, analysis)
gated_band6_tokenless = \
    ex.gated_band6_tokenless_surface_analysis(
        clauses, amb, analysis)
gated_band7 = ex.gated_band7_surface_analysis(
    clauses, amb, analysis)
gated_band7_must_tokenless = \
    ex.gated_band7_must_tokenless_surface_analysis(
        clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler42 (header grew)
pairs = gated_band7_must_tokenless["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]
surface = set(analysis["surface"])
band = set(analysis["surface_band_tokens"])
band2 = set(analysis["surface_band2_tokens"])
band3 = set(analysis["surface_band3_tokens"])
band4 = set(analysis["surface_band4_tokens"])
band5 = set(analysis["surface_band5_tokens"])
band6 = set(analysis["surface_band6_tokens"])
band7 = set(analysis["surface_band7_tokens"])
lower = surface | band | band2 | band3 | band4 | band5 \
    | band6
sdf = analysis["sdf"]


def coded(c):
    return bool(c["th_emit"] or c["th_mention"])


def live(c):
    return not c["mention"] and not c["historical"]


# --- slice definition -----------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
prior_main = {(a, b) for rows in (
    gated["main_pairs"], gated_coded["main_pairs"],
    gated_band["main_pairs"], gated_band2["main_pairs"],
    gated_band3["main_pairs"], gated_band4["main_pairs"],
    gated_band5["main_pairs"], gated_band6["main_pairs"],
    gated_band6_tokenless["main_pairs"],
    gated_band7["main_pairs"])
    for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"],
    gated_band6["amb_pairs"], gated_band7["amb_pairs"])
    for a, b, _t in rows}
check("main slice 539: live must x mustNot, shared "
      "df > 54 band token (the single token J:場合 "
      "df 68), no shared df 2..54 surface / backtick "
      "token or thEmit code, must side token-less, "
      "at least one coded side, disjoint from every "
      "existing channel and the compiler23/26/27/28/"
      "29/30/31/32/33/34 slices; clauses 527 / amb "
      "70 unchanged; no ambiguous list (amb_pairs "
      "empty)",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 539
      and gated_band7_must_tokenless["amb_pairs"] == []
      and band7 == {"J:場合"}
      and sdf["J:場合"] == 68
      and sdf["K:グリフ"] == 54
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and not clauses[a]["obj_tokens"]
              and (coded(clauses[a])
                   or coded(clauses[b]))
              and toks == ["J:場合"]
              and not (clauses[a]["surface_tokens"]
                       & clauses[b]["surface_tokens"]
                       & lower)
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel)
      and not (set(mpairs) & prior_main))
check("partition arithmetic: gated shared-surface "
      "6833 = compiler23 67 + compiler26 627 + "
      "compiler27 552 + compiler28 552 + compiler29 "
      "505 + compiler30 577 + compiler31 432 + "
      "compiler32 403 + compiler33 335 + compiler34 "
      "508 + compiler35 539 + residual 1736 (main), "
      "1100 = 95 + 0 + 86 + 91 + 67 + 67 + 17 + 303 "
      "+ 0 + 275 + 0 + 99 (ambiguous); partition/"
      "channel counts unchanged",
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
      and 6833 - len(gated["main_pairs"])
      - len(gated_coded["main_pairs"])
      - len(gated_band["main_pairs"])
      - len(gated_band2["main_pairs"])
      - len(gated_band3["main_pairs"])
      - len(gated_band4["main_pairs"])
      - len(gated_band5["main_pairs"])
      - len(gated_band6["main_pairs"])
      - len(gated_band6_tokenless["main_pairs"])
      - len(gated_band7["main_pairs"])
      - len(mpairs) == 1736
      and 1100 - len(gated["amb_pairs"])
      - len(gated_coded["amb_pairs"])
      - len(gated_band["amb_pairs"])
      - len(gated_band2["amb_pairs"])
      - len(gated_band3["amb_pairs"])
      - len(gated_band4["amb_pairs"])
      - len(gated_band5["amb_pairs"])
      - len(gated_band6["amb_pairs"])
      - len(gated_band7["amb_pairs"]) == 99
      and (len(analysis["pairs"]),
           len(analysis["generic_pairs"]),
           len(analysis["surface_pairs"]),
           len(analysis["overflow_pairs"]))
      == (65, 241, 292, 2301)
      and (len(amb_an["strong"]),
           len(amb_an["weak_generic_pairs"]),
           len(amb_an["rare_pairs"]),
           len(amb_an["weak_surface_pairs"]),
           len(amb_an["overflow_pairs"]))
      == (76, 355, 19, 212, 1163))


# The slice is exactly the must-side token-less part
# of the compiler34 gated residual sharing a df > 54
# band token; the remaining residual is the
# must-backticked / mustNot-token-less case
# remainder plus the eligible-df 0..1 layer.
def gated_residual(extra_main):
    main_res, amb_res = [], []
    covered = main_channel | prior_main | extra_main
    for a, x in enumerate(clauses):
        if not live(x) or x["modality"] != "must":
            continue
        for b, y in enumerate(clauses):
            if not live(y) or y["modality"] != "mustNot":
                continue
            if (a, b) in covered:
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                main_res.append((a, b, sorted(sh)))
    covered_amb = amb_covered | prior_amb
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = ex.AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if (ai, ci) in covered_amb:
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            sh = x["surface_tokens"] & y["surface_tokens"]
            if sh:
                amb_res.append((ai, ci, sorted(sh)))
    return main_res, amb_res


res34_main, res34_amb = gated_residual(set())
check("slice = must-side token-less part of the "
      "compiler34 residual (2275/99) sharing a "
      "df > 54 band token, pair-for-pair; band split "
      "arithmetic token-less-side case remainder "
      "main 1554 = compiler35 539 + must-backticked/"
      "mustNot-token-less remainder 1015, ambiguous "
      "case sharing 0 = 0 + 0",
      len(res34_main) == 2275 and len(res34_amb) == 99
      and {(a, b) for a, b, sh in res34_main
           if set(sh) & band7
           and not clauses[a]["obj_tokens"]}
      == set(mpairs)
      and sum(1 for _a, _b, sh in res34_main
              if set(sh) & band7) == 1554
      and sum(1 for a, b, sh in res34_main
              if set(sh) & band7
              and clauses[a]["obj_tokens"]
              and not clauses[b]["obj_tokens"]) == 1015
      and sum(1 for _a, _b, sh in res34_amb
              if set(sh) & band7) == 0)
main_res, amb_res = gated_residual(set(mpairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 54 for d in dfs):
        return "all_dfgt54"
    if any(d > 54 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual: main 1736 "
      "(must-backticked/mustNot-token-less case "
      "remainder 1015, all coded on at least one "
      "side / eligible-df<=1 721, eligible df0 only "
      "671) / ambiguous 99 (case sharing 0, eligible "
      "df0 only 74); no pair shares a df 2..54 "
      "dictionary token, and no both-backticked or "
      "must-side token-less pair shares a df > 54 "
      "token",
      len(main_res) == 1736 and len(amb_res) == 99
      and all(not (set(sh) & lower)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfgt54": 1005, "mixed": 10,
          "all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfle1": 99}
      and sum(1 for _a, _b, sh in main_res
              if "J:場合" in sh) == 1015
      and sum(1 for _a, _b, sh in amb_res
              if "J:場合" in sh) == 0
      and all(clauses[a]["obj_tokens"]
              and not clauses[b]["obj_tokens"]
              and (coded(clauses[a])
                   or coded(clauses[b]))
              for a, b, sh in main_res
              if "J:場合" in sh)
      and sum(1 for _a, _b, sh in main_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 671
      and sum(1 for _a, _b, sh in amb_res
              if residual_class(sh) == "all_dfle1"
              and all(sdf.get(t, 0) == 0 for t in sh))
      == 74)
check("slice shape: main 32 must / 29 mustNot, cond "
      "classes [0,0,491,48], same-line 0, same-section "
      "48, coded side must-only 190 / mustNot-only "
      "198 / both 151 / neither 0, backtick shape "
      "both-token-less 357 / must-token-less-"
      "mustNot-backticked 182, shared band token "
      "J:場合 539, also sharing K:グリフ 0, "
      "multi-token pairs 38; duplicate segments "
      "123=124, 133=134, 146=147, 433=434, 448=449, "
      "477=478, 491=492; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 32
      and len({b for _a, b in mpairs}) == 29
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [0, 0, 491, 48]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and sum(1 for a, b in mpairs
              if clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]) == 48
      and (sum(coded(clauses[a])
               and not coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a])
               and coded(clauses[b])
               for a, b in mpairs),
           sum(coded(clauses[a]) and coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a])
               and not coded(clauses[b])
               for a, b in mpairs))
      == (190, 198, 151, 0)
      and (sum(not clauses[a]["obj_tokens"]
               and not clauses[b]["obj_tokens"]
               for a, b in mpairs),
           sum(bool(not clauses[a]["obj_tokens"]
                    and clauses[b]["obj_tokens"])
               for a, b in mpairs))
      == (357, 182)
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks)
      == {"J:場合": 539}
      and sum(1 for a, b in mpairs
              if "K:グリフ" in clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 0
      and sum(1 for a, b in mpairs
              if len(clauses[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 38
      and clauses[123]["segment"]
      == clauses[124]["segment"]
      and clauses[133]["segment"]
      == clauses[134]["segment"]
      and clauses[146]["segment"]
      == clauses[147]["segment"]
      and clauses[433]["segment"]
      == clauses[434]["segment"]
      and clauses[448]["segment"]
      == clauses[449]["segment"]
      and clauses[477]["segment"]
      == clauses[478]["segment"]
      and clauses[491]["segment"]
      == clauses[492]["segment"]
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand7MustTokenlessSurfaceCandidatePairs "
      "literal (chunked proof, target 100) equals the "
      "Python slice pair-for-pair, in order; "
      "non-vacuity theorem and predicate present; no "
      "ambiguous list",
      lean_pairs(
          "gatedBand7MustTokenlessSurfaceCandidatePairs")
      == mpairs
      and "theorem gated_band7_must_tokenless_surface_"
          "nonvacuous" in lean
      and "def gatedBand7MustTokenlessSurface"
          "ConflictPair" in lean
      and "ambGatedBand7MustTokenless" not in lean)

# --- thematic buckets ------------------------------------------
# Clause-index ranges as in compiler29-34, with the
# scope_decl range (172-220) empty in this slice:
# lex_type (0-84), selector (85-171), resource_table
# (221-296), phase_when (297-334), stack_call
# (335-400), stab_modify (401-492), diag_helper
# (493-526).
BUCKETS = {
    'lex_type': [19, 21, 32, 77],
    'selector': [88, 93, 132, 133, 144, 146, 148, 151, 157, 161, 167],
    'resource_table': [276, 283],
    'phase_when': [297],
    'stack_call': [390, 394],
    'stab_modify': [433, 434, 442, 448, 449, 477, 478],
    'diag_helper': [498, 510, 513, 516, 523],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("7 thematic buckets partition the 32 must "
      "members of the main slice",
      len(union) == 32 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 4, "selector": 11,
          "resource_table": 2, "phase_when": 1,
          "stack_call": 2, "stab_modify": 7,
          "diag_helper": 5})

# --- adjudication (29 mustNot groups; C exceptions named) ---
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
50: ('silently accessing an adjacent slot when a dynamic index is out of range in normal code; members share 場合 only (498 contour-index constant requirement is another index domain)', {}),
73: ('emitting TH044 for a dynamic tape element-access index (only a constant index outside [0, N-1] is TH025); members share 場合 only (498 contour-index TH044 priority is another constant-required context, not the tape index)', {}),
82: ('letting a non-0/1 value generated by unsafe/asm affect normal-code semantics (later behaviour is outside the guarantee); members share 場合 only (390/394 arithmetic guards are not in this group and do not authorize such an effect)', {}),
86: ('overwriting a duplicate static constraint on the same vertex/axis instead of TH068, or emitting TH203 for the idempotent single-stem alias duplicate; members share 場合 only (157 TH068-stop counterpart is not in this slice, shared thEmit TH068; 148/510 TH067 ambiguity stop is a different diagnostic)', {}),
97: ('truncating a curve-segment candidate to part of a chord instead of including every original vertex of the segment; 148/510 TH067 ambiguity stop are the complementary selector-extraction boundary, the rest share 場合 only (88/93 candidate-definition counterparts are not in this slice, shared df 2..54 tokens)', {'C':[148,510]}),
121: ('choosing among tied candidates by an extra key instead of collapsing identical-constituent candidates then TH067; 88/93 candidate-edge and duplicate-vertex closure, 133/144/146/151 exact-judgment and undetermined handling and 161 inclined-edge same-rule extraction are the complementary selector boundary, the rest share 場合 only (148/510 TH067 counterparts are not in this slice, shared df 2..54 tokens)', {'C':[88,93,133,144,146,151,161]}),
123: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection; 88/93 candidate identity, 133/144/146/151 exact-judgment and undetermined handling and 510 TH067 when selection changes the result are the complementary boundary (disjoint conditions, not a contradiction), the rest share 場合 only (132 optimization-result, 148 undetermined and 161 inclined-edge counterparts are not in this group, shared df 2..54 tokens)', {'C':[88,93,133,144,146,151,510]}),
124: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection; same members and reading as 123', {'C':[88,93,133,144,146,151,510]}),
134: ('changing the conclusion by float pre-judgment approximation instead of falling to exact judgment near the boundary; 148/510 TH067 ambiguity stop are the complementary exact-judgment boundary, the rest share 場合 only (133/144/146/151 exact-judgment counterparts are not in this slice, shared df 2..54 tokens; 133 segment is identical to this segment)', {'C':[148,510]}),
141: ('depending on candidate scan order, or TH067 when only one component remains; 88/93 candidate identity, 133/144/146/151 exact-judgment and undetermined handling and 161 inclined-edge extraction are the complementary selector-determinism boundary, the rest share 場合 only (148/510 TH067 and 516 arithmetic-reference consistency do not authorize scan-order dependence)', {'C':[88,93,133,144,146,151,161]}),
147: ('declaring undetermined by float-estimate closeness when the certified interval can be refined outside the band; members share 場合 only (146/148/151 undetermined counterparts are not in this slice, shared df 2..54 tokens; 146 segment is identical to this segment)', {}),
163: ('emitting SLOOP[] or SHP[1/0] for an edge with zero non-representative points; members share 場合 only (164/307 SHP batch-splitting counterparts are not in this slice, shared SLOOP/SHP backtick tokens)', {}),
178: ('a value-carrying return in a void function or a bare return in a value-returning function instead of TH021; members share 場合 only (179 void implicit-return counterpart is not in this slice, shared return backtick token)', {}),
212: ('continuing generation as unknown or escaping to undefined behaviour when the effect is not statically determined instead of TH115; 390 Safe-mode shift guard synthesis and 394 division-by-+-1 early return are the complementary known-handling boundary, the rest share 場合 only (77 UPEM division overflow prevention is a different mechanism)', {'C':[390,394]}),
223: ('layout order/format changes outside the enumerated choices without an individual semantic-equivalence proof; members share 場合 only (442 serializer-rebuild equivalence counterpart is not in this slice, shared df 2..54 tokens)', {}),
272: ('emitting the TH201 MetricOverlap warning for a declared zero-width glyph with omitted or geometrically consistent rsb; members share 場合 only, none sets advance/rsb (293 isFixedPitch zero-advance counterpart is not in this slice, shared metrics backtick token)', {}),
300: ('reporting TH002 instead of prioritizing TH068 when both hold in the same glyph; members share 場合 only (157 TH068-stop counterpart is not in this slice, shared df 2..54 tokens; 148/510 TH067 and 297 TH069 are different diagnostics)', {}),
306: ('emitting SLOOP[] or SHP[1/0] for an edge with zero non-representative points; members share 場合 only (307/164 SHP batch-splitting counterparts are not in this slice, shared SLOOP/SHP backtick tokens)', {}),
318: ('leaving the round-distance or minimum-distance bit set in MDRP/MIRP under PreserveNativeOutlines (or an MDAP[1] rounding touch instead of MDAP[0]); members share 場合 only (316 PreserveNativeOutlines counterpart is not in this slice, shared df 2..54 tokens)', {}),
333: ('changing S or the diagnostic by implementation, treating an interval-narrowable unknown write as known; members share 場合 only (148/510 selector undetermined handling is a different mechanism)', {}),
337: ('changing the Unknown classification, L = G, or guard insertion because interval analysis narrows the runtime range; members share 場合 only, none reclassifies Unknown (148/510 selector undetermined is not the Unknown classification)', {}),
357: ('changing position by scan order or function declaration order when multiple cycles exist; 167 TH064 circular-interpolation stop is the complementary cycle boundary, the rest share 場合 only', {'C':[167]}),
413: ('silently dropping the exception arm instead of TH004 for no candidate or TH067 for a non-unique left-hand selector candidate; 88/93 candidate identity, 133/144/146/151 exact-judgment and undetermined handling are the complementary selector boundary, the rest share 場合 only (148/510 TH067 and 161 inclined-edge counterparts are not in this group, shared df 2..54 tokens)', {'C':[88,93,133,144,146,151]}),
491: ('leaving partial output (or the temporary file) on mid-way failure instead of deleting it; members share 場合 only, no fatal-error duty authorizes partial output (the atomicity mechanism is separate, as in earlier rounds)', {}),
492: ('leaving partial output (or the temporary file) on mid-way failure instead of deleting it; same members and reading as 491', {}),
496: ('converting missing/invalid/duplicate contour items to TH004/TH067 instead of TH071/TH070/TH072; 148/510 TH067 ambiguity stop and 513 TH070 unsupported profile are the complementary diagnostic-classification boundary (different triggers), the rest share 場合 only', {'C':[148,510,513]}),
497: ('silently choosing a candidate by an implementation-specific heuristic when extraction is ambiguous; members share 場合 only (148/510 TH067 counterparts are not in this slice, shared df 2..54 tokens)', {}),
501: ('generating output when a fatal error exists; 157/167/276/448/449/498/510/513 error-stop and diagnostic-emission duties are the complementary fatal-error boundary', {'C':[157,167,276,448,449,498,510,513]}),
507: ('treating a prep/glyf error result (error return or mid-hinting abort, depending on rasterizer load mode) as normal completion; 448/449 unprovable-reference TH073 stop are the complementary error-handling boundary, the rest share 場合 only', {'C':[448,449]}),
}


def adjudicate(pair_rows, table, buckets, group_pos):
    """Split each group into bucket subclusters.

    group_pos is the index of the group key in each
    (a, b, toks) row; the other side is the member.
    Returns (ok, cats, n_subclusters, rationales,
    named_total).  ok requires: group set equals table
    keys; exception clauses are distinct members of
    their group; the bucket subclusters of the
    remaining members are disjoint and cover them
    exactly; every rationale (exception and
    subcluster) names every member clause in it, and
    the named members across all rationales cover
    every pair exactly once (zero omissions).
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
check("main adjudication covers slice exactly once "
      "via bucket subclusters (539 pairs, 29 groups), "
      "every rationale naming all its members "
      "(named 539, omissions 0)",
      adj_ok and sum(cats.values()) == 539
      and named == 539,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 54 / D 485, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 54, "D": 485}, f"{dict(cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler35 slice main=539 / "
      "ambiguous=0 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38) and outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 35" in lean_head
      and "gatedBand7MustTokenlessSurfaceCandidatePairs"
      in lean_head
      and "539" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / negative controls ------------------
def synth(mod, surf=(), obj=(), th=(), mention=False,
          historical=False):
    return dict(modality=mod, mention=mention,
                historical=historical, th_emit=list(th),
                th_mention=[], obj_tokens=set(obj),
                surface_tokens=set(surf))


fake_analysis = {"surface": ["J:甲"],
                 "surface_band_tokens": ["J:乙"],
                 "surface_band2_tokens": ["J:丙"],
                 "surface_band3_tokens": ["J:丁"],
                 "surface_band4_tokens": ["J:戊"],
                 "surface_band5_tokens": ["J:己"],
                 "surface_band6_tokens": ["J:庚"],
                 "surface_band7_tokens": ["J:辛"]}
cls = [synth("must", surf={"J:辛"}),
       synth("mustNot", surf={"J:辛"}, obj={"b"}),
       synth("mustNot", surf={"J:辛"}),
       synth("mustNot", surf={"J:辛", "J:甲"},
             obj={"b"}),
       synth("must", surf={"J:辛"}, obj={"a"}),
       synth("mustNot", surf={"J:壬"}, obj={"b"}),
       synth("must", surf={"J:辛"}, th=[7]),
       synth("mustNot", surf={"J:辛"}, obj={"b"},
             th=[7])]
g = ex.gated_band7_must_tokenless_surface_analysis(
    cls, [], fake_analysis)
check("synthetic main: must-token-less coded "
      "band7-sharing pairs are the slice (mustNot "
      "backticked or token-less; df 2..5 token "
      "present but unshared still fires); must "
      "backticked (compiler34 slice / residual "
      "remainder), both code-less (overflow channel), "
      "shared thEmit code and unshared band7 token "
      "are not; no ambiguous list",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 7), (6, 1), (6, 2), (6, 3)]
      and g["amb_pairs"] == [])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31"),
                  ("J:庚", "df 39..54 tier, compiler32/33")):
    g = ex.gated_band7_must_tokenless_surface_analysis(
        [synth("must", surf={tok, "J:辛"}, th=[7]),
         synth("mustNot", surf={tok, "J:辛"},
               obj={"b"})],
        [], fake_analysis)
    check(f"synthetic main negative: a pair sharing a "
          f"{tier.split(' tier')[0]} token as well as "
          f"the band7 token is not in the slice "
          f"({tier})",
          g["main_pairs"] == [])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"x"},
                  surface_tokens={"J:辛"}),
             dict(amb_name="ambProhib", historical=False,
                  th_emit=[], obj_tokens=set(),
                  surface_tokens={"J:辛"})]
g = ex.gated_band7_must_tokenless_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: no ambiguous list whatever the "
      "segment/clause coding (ambiguous token-less "
      "remainder is the ambiguous overflow channel)",
      g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in pairs if p[1] != 507], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 539
bad_table = dict(ADJ)
bad_table[501] = (ADJ[501][0],
                  {"C": [157, 999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(19)
buck_ok, _c, _s, _r, _n = adjudicate(
    pairs, ADJ, tampered, 1)
check("negative controls: dropped main group, "
      "out-of-group named clause, and bucket with a "
      "clause removed are rejected",
      not drop_ok and not bad_ok and not buck_ok)

# --- generator/sync freshness ----------------------------------
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script),
         "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, "
      "not absorbed; compiler35 gated-surface "
      "df > 54 band tier must-side token-less "
      "sub-tier outside candidate generation "
      "enumerated in Lean + adjudicated main 539 / "
      "amb 0, main C 54 / D 485, confirmed "
      "contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38) "
      "(must-backticked/mustNot-token-less case "
      "remainder 1015/0 + eligible-df 0..1 layer "
      "721/99) and remaining outside partition "
      "counted in the header and UNADJUDICATED; "
      "absence of contradiction unproven; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
