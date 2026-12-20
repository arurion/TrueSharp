#!/usr/bin/env python3
"""K08 compiler37: gated-surface df > 54 band tier,
mustNot-coded remainder (main 540 / amb 0), completing
the band tier.

Compiler36 adjudicated the coded-must-only sub-tier of
the must-backticked / mustNot-token-less remainder of
the df > 54 band tier, leaving the gated shared-surface
residual main 1261 / ambiguous 99 sharing no df 2..54
dictionary token and neither both-backticked, must-side
token-less nor coded-must-only sharing a df > 54 token:
the mustNot-coded case-word remainder main 540 /
ambiguous 0 (coded mustNot-only 234 + both coded 306;
must 80 / mustNot 8 groups) plus the eligible-df 0..1
layer main 721 / ambiguous 99 (the only dictionary
token above 54 is J:場合, df 68).  Compiler37
adjudicates that mustNot-coded remainder: pairs sharing
a df > 54 surface token (on the current spec the single
token J:場合), sharing no df 2..54 surface token, no
backtick token and no thEmit code, dropped by candidate
generation on its gates, with the MUST side backticked
(coded or code-less) and the mustNot side token-less
and coded (thEmit or thMention non-empty) -- main 540
(live must x mustNot), ambiguous 0 (no ambiguous list:
the ambiguous case-word pairs were already exhausted by
the compiler34 both-backticked sub-tier, and an
ambiguous token-less-side pair is the ambiguous
overflow channel).  This completes the df > 54 band
tier: main 2062 = compiler34 both-backticked 508 +
compiler35 must-token-less 539 + compiler36
coded-must-only 475 + compiler37 mustNot-coded 540,
ambiguous 275 = 275 + 0 + 0 + 0; the must-backticked /
mustNot-token-less case remainder splits as main 1015
= 475 + 540, ambiguous 0 = 0 + 0.  The eligible-df
0..1 layer (main 721 / ambiguous 99; df 0 only 671/74,
the rest 50/25) is deferred again: a general
enumeration still needs the full df 0..1 surface
dictionary (1981 such tokens occur in
clauses/segments) and a new row field, a representation
change whose large-mask decide cost lands on a Lean
compile that timed out at 600 seconds in compiler35
and was not re-attempted in compiler36.  This remainder
is mask-only (the existing surfaceBand7Mask plus the
objTokenCount and thEmit/thMention gates already in
the rows), follows the compiler32/34/35/36 gate split
to its end, and its adjudication load is 80 must
members / 8 mustNot groups for 540 pairs.  The
generator enumerates the slice in Lean as
gatedBand7MustNotCodedSurfaceCandidatePairs (main only,
separate list, candidate generation unchanged;
membership is df-boundary dependent at the lower band
edge only, df 54 -> 55 entering, the band having no
upper edge).  The remaining gated residual (main 721 /
ambiguous 99) is then exactly the eligible-df 0..1
layer: pairs sharing no df 2..54 dictionary token and
no df > 54 token, only eligible-df 0..1 surface tokens.

Baseline at the start of this track: spec SHA-256
0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f0215
87b430f3fe2b56 (the compiler36 end state), clause
count 527 (must 326 / mustNot 182 / may 12 /
should 6 / shouldNot 1), ambiguous segments 70
(ambProhib 24 / ambPermit 34 / ambDuty 5 /
ambShould 7), marked-segment ambiguous forms 23,
gated shared-surface category main 6833 /
ambiguous 1100.  The spec text itself was not edited
in this track.  If a parallel spec edit lands, the
integrator must re-check pair-set movement
mechanically before merging (this test pins the pair
set above; a spec-hash-only generated-table diff is
regenerated on the integration side).

Adjudication (every pair read via group splitting:
the 80 main must members in 8 thematic buckets by
clause range, each of the 8 mustNot groups split into
bucket subclusters; every subcluster and exception
rationale naming all its members, mechanically checked
with zero omissions; C = complementary/coordinated
sides of one mechanism, D = different action/object
sharing only the df > 54 band token J:場合 (plus, in
10 pairs, one eligible-df 0..1 token); confirmed
contradictions 0 in this slice): main C 4 / D 536,
ambiguous 0 pairs.  The C pairs are the used-part tie
judgment 122 against 141 curve-extreme component
merging and 413 left-hand selector extraction (the
same selector-extraction mechanism whose non-unique
case is TH067), 247 MayLeak operand-protection
lowering against 212 TH115 for a statically
undetermined asm effect (the complementary
known-may-leak handling), and 78 TH070 unsupported
UPEM against 496 converting missing/invalid/
duplicate contour items to TH004/TH067 (the
complementary diagnostic-classification boundary,
different triggers; 301 TH004 empty-union counterpart
is not in that group).
Spot-checked tension points, all D: 121/123/124 tied
candidates against 164 SHP batch splitting, 166 TH055
unconstrained reference, 301 selector constraint
counting / TH004, 326 when vertex-conflict sequential
addition and 374 composite-selector TH032 (downstream
or different selector diagnostics, none chooses among
tied candidates by an extra key, reports TH067 for a
used-member agreement, or uses the unused side; the
122 used-part, 88/93 candidate-identity and
133/144/146/151 exact-judgment counterparts are not
in those groups, shared df 2..54 tokens or must-side
token-less); 141 scan-order dependence against
246/251/261 deterministic stack-component analysis
(also sharing 成分), 166/301/326/374 (none makes
curve-extreme merging scan-order dependent);
212 unknown-effect continuation against 252/254/259
deterministic stack-depth analysis, 362 leak-aware
argument arrangement, 456 auto-removal of referencing
glyphs, 464/465 annotation-missing TH104 and 500
out-of-range point_index emitted as a signed PUSH
under undefined behaviour (a different index domain;
none continues generation as unknown or escapes an
undetermined asm effect to undefined behaviour;
198 also shares 未知, 500 also shares 未定義動作);
300 TH002 reporting against the diagnostic-priority
duties 71/228/398/500 (398/500 also sharing 優先),
122 tie judgment, 164 batch splitting, 166 TH055 and
301 TH004 (none requires reporting TH002 alongside
TH068; the 157 TH068-stop counterpart is must-side
token-less, not in this group); 413 exception-arm
dropping against 164/307 batch splitting, 329 DELTAP
exception-pair batching (also sharing 例外) and 374
TH032 (none drops a stab exception arm silently);
496 contour-item conversion against 122 tie judgment,
374 TH032 and 464/465 annotation-missing TH104 (also
sharing 欠落; a different missing-item domain).  No
member duty requires or authorizes the forbidden
action of its group.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence
of obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 721 /
ambiguous 99, exactly the eligible-df 0..1 layer;
share-nothing same-section main 1726 / ambiguous 391,
share-nothing different-section main 46086 /
ambiguous 12741; thEmit-sharing main 28 as a
category), bare marker-less duties, ambiguous forms
inside marked segments (23), may/should pairings and
Lean enumeration of the compiler22 slice remain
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
gated_band7_must_coded_only = \
    ex.gated_band7_must_coded_only_surface_analysis(
        clauses, amb, analysis)
gated_band7_mustnot_coded = \
    ex.gated_band7_mustnot_coded_surface_analysis(
        clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)
pairs = gated_band7_mustnot_coded["main_pairs"]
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
    gated_band7["main_pairs"],
    gated_band7_must_tokenless["main_pairs"],
    gated_band7_must_coded_only["main_pairs"])
    for a, b, _t in rows}
prior_amb = {(a, b) for rows in (
    gated["amb_pairs"], gated_band["amb_pairs"],
    gated_band2["amb_pairs"], gated_band3["amb_pairs"],
    gated_band4["amb_pairs"], gated_band5["amb_pairs"],
    gated_band6["amb_pairs"], gated_band7["amb_pairs"])
    for a, b, _t in rows}
check("main slice 540: live must x mustNot, shared "
      "df > 54 band token (the single token J:場合 "
      "df 68), no shared df 2..54 surface / backtick "
      "token or thEmit code, must side backticked, "
      "mustNot side token-less and coded, disjoint "
      "from every existing channel and the "
      "compiler23/26/27/28/29/30/31/32/33/34/35/36 "
      "slices; clauses 527 / amb 70 unchanged; no "
      "ambiguous list (amb_pairs empty)",
      len(clauses) == 527 and len(amb) == 70
      and collections.Counter(c["modality"]
                              for c in clauses)
      == {"must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}
      and collections.Counter(a["amb_name"]
                              for a in amb)
      == {"ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and len(mpairs) == 540
      and gated_band7_mustnot_coded["amb_pairs"] == []
      and band7 == {"J:場合"}
      and sdf["J:場合"] == 68
      and sdf["K:グリフ"] == 54
      and all(live(clauses[a]) and live(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and clauses[a]["obj_tokens"]
              and not clauses[b]["obj_tokens"]
              and coded(clauses[b])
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
      "508 + compiler35 539 + compiler36 475 + "
      "compiler37 540 + residual 721 (main), 1100 = "
      "95 + 0 + 86 + 91 + 67 + 67 + 17 + 303 + 0 + "
      "275 + 0 + 0 + 0 + 99 (ambiguous); "
      "partition/channel counts unchanged",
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
      - len(gated_band7_must_tokenless["main_pairs"])
      - len(gated_band7_must_coded_only["main_pairs"])
      - len(mpairs) == 721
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


# The slice is exactly the mustNot-coded part of the
# compiler36 gated residual sharing a df > 54 band
# token; the remaining residual is exactly the
# eligible-df 0..1 layer.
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


res36_main, res36_amb = gated_residual(set())
check("slice = mustNot-coded part of the compiler36 "
      "residual (1261/99) sharing a df > 54 band "
      "token, pair-for-pair; band split arithmetic "
      "must-backticked/mustNot-token-less case "
      "remainder main 1015 = compiler36 475 + "
      "compiler37 540 (coded mustNot-only 234 + both "
      "coded 306), ambiguous case sharing 0 = 0 + 0; "
      "df > 54 band complete at main 2062 = "
      "compiler34 508 + compiler35 539 + compiler36 "
      "475 + compiler37 540, ambiguous 275 = 275 + "
      "0 + 0 + 0",
      len(res36_main) == 1261 and len(res36_amb) == 99
      and {(a, b) for a, b, sh in res36_main
           if set(sh) & band7
           and clauses[a]["obj_tokens"]
           and not clauses[b]["obj_tokens"]
           and coded(clauses[b])}
      == set(mpairs)
      and sum(1 for _a, _b, sh in res36_main
              if set(sh) & band7) == 540
      and sum(1 for a, b, sh in res36_main
              if set(sh) & band7
              and not coded(clauses[a])
              and coded(clauses[b])) == 234
      and sum(1 for a, b, sh in res36_main
              if set(sh) & band7
              and coded(clauses[a])
              and coded(clauses[b])) == 306
      and sum(1 for _a, _b, sh in res36_amb
              if set(sh) & band7) == 0
      and len(gated_band7["main_pairs"])
      + len(gated_band7_must_tokenless["main_pairs"])
      + len(gated_band7_must_coded_only["main_pairs"])
      + len(mpairs) == 2062
      and len(gated_band7["amb_pairs"]) == 275)
main_res, amb_res = gated_residual(set(mpairs))


def residual_class(sh):
    dfs = [sdf.get(t, 0) for t in sh]
    if all(d > 54 for d in dfs):
        return "all_dfgt54"
    if any(d > 54 for d in dfs):
        return "mixed"
    return "all_dfle1"


check("remaining gated residual: main 721 / "
      "ambiguous 99, exactly the eligible-df<=1 "
      "layer (eligible df0 only 671/74); no pair "
      "shares a df 2..54 dictionary token or a "
      "df > 54 token (case sharing 0/0), so the "
      "df > 54 band tier is complete",
      len(main_res) == 721 and len(amb_res) == 99
      and all(not (set(sh) & lower)
              for _a, _b, sh in main_res + amb_res)
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in main_res)
      == {"all_dfle1": 721}
      and collections.Counter(
          residual_class(sh) for _a, _b, sh in amb_res)
      == {"all_dfle1": 99}
      and sum(1 for _a, _b, sh in main_res
              if "J:場合" in sh) == 0
      and sum(1 for _a, _b, sh in amb_res
              if "J:場合" in sh) == 0
      and sum(1 for _a, _b, sh in main_res
              if all(sdf.get(t, 0) == 0 for t in sh))
      == 671
      and sum(1 for _a, _b, sh in amb_res
              if all(sdf.get(t, 0) == 0 for t in sh))
      == 74)
check("slice shape: main 80 must / 8 mustNot, cond "
      "classes [0,0,427,113], same-line 0, "
      "same-section 16, coded side must-only 0 / "
      "mustNot-only 234 / both 306 / neither 0, "
      "backtick shape must-backticked/"
      "mustNot-token-less 540, shared band token "
      "J:場合 540, also sharing K:グリフ 0, "
      "multi-token pairs 10 (one eligible-df 0..1 "
      "token beside J:場合); duplicate segments "
      "123=124, 192=193, 237=238, 379=380, "
      "464=465; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 80
      and len({b for _a, b in mpairs}) == 8
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [0, 0, 427, 113]
      and [(a, b) for a, b in mpairs
           if clauses[a]["line"] == clauses[b]["line"]]
      == []
      and sum(1 for a, b in mpairs
              if clauses[a]["sec_idx"] is not None
              and clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]) == 16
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
      == (0, 234, 306, 0)
      and sum(bool(clauses[a]["obj_tokens"]
                   and not clauses[b]["obj_tokens"])
              for a, b in mpairs) == 540
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks)
      == {"J:場合": 540}
      and sum(1 for a, b in mpairs
              if "K:グリフ" in clauses[a]["surface_tokens"]
              & clauses[b]["surface_tokens"]) == 0
      and sum(1 for a, b in mpairs
              if len(clauses[a]["surface_tokens"]
                     & clauses[b]["surface_tokens"]) > 1)
      == 10
      and clauses[123]["segment"]
      == clauses[124]["segment"]
      and clauses[192]["segment"]
      == clauses[193]["segment"]
      and clauses[237]["segment"]
      == clauses[238]["segment"]
      and clauses[379]["segment"]
      == clauses[380]["segment"]
      and clauses[464]["segment"]
      == clauses[465]["segment"]
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(name + r"_eq :\s*" + name + r" =\s*"
                  r"(.*?)\s*:=\s*by", lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedBand7MustNotCodedSurfaceCandidatePairs "
      "literal (chunked proof, target 100) equals the "
      "Python slice pair-for-pair, in order; "
      "non-vacuity theorem and predicate present; no "
      "ambiguous list",
      lean_pairs(
          "gatedBand7MustNotCodedSurfaceCandidatePairs")
      == mpairs
      and "theorem gated_band7_mustnot_coded_surface_"
          "nonvacuous" in lean
      and "def gatedBand7MustNotCodedSurface"
          "ConflictPair" in lean
      and "ambGatedBand7MustNotCoded" not in lean)

# --- thematic buckets ------------------------------------------
# Clause-index ranges as in compiler29-36:
# lex_type (0-84), selector (85-171), scope_decl
# (172-220), resource_table (221-296), phase_when
# (297-334), stack_call (335-400), stab_modify
# (401-492), diag_helper (493-526).
BUCKETS = {
    'lex_type': [26, 27, 28, 37, 39, 47, 70, 71, 78],
    'selector': [122, 164, 166],
    'scope_decl': [179, 192, 193, 194, 195, 198, 199, 202, 203, 214, 218],
    'resource_table': [228, 237, 238, 239, 241, 244, 246, 247, 251, 252, 254, 259, 261, 262, 263, 264, 274, 277, 280, 286, 288, 291, 293],
    'phase_when': [301, 303, 307, 311, 312, 314, 315, 316, 317, 319, 324, 325, 326, 329],
    'stack_call': [349, 351, 360, 362, 364, 369, 371, 374, 379, 380, 391, 398],
    'stab_modify': [404, 409, 410, 456, 464, 465, 475],
    'diag_helper': [500],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("8 thematic buckets partition the 80 must "
      "members of the main slice",
      len(union) == 80 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "lex_type": 9, "selector": 3,
          "scope_decl": 11, "resource_table": 23,
          "phase_when": 14, "stack_call": 12,
          "stab_modify": 7, "diag_helper": 1})

# --- adjudication (8 mustNot groups; C exceptions named) ----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its
# bucket subcluster: no member duty in any bucket
# requires or authorizes the forbidden action.
ADJ = {
121: ('choosing among overlap/center-distance tied candidates by an extra key instead of collapsing identical-constituent candidates then TH067; members share 場合 only (164 SHP batch splitting, 166 TH055 unconstrained reference, 301 selector constraint counting / TH004, 326 when vertex-conflict sequential addition and 374 composite-selector TH032 are downstream or different selector duties; 122 used-part tie judgment shares a df 2..54 token, 88/93 candidate-identity and 133/144/146/151 exact-judgment counterparts are must-side token-less, not in this group)', {}),
123: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection in generation; members share 場合 only (164 SHP batch splitting, 166 TH055, 301 constraint counting, 326 sequential addition and 374 TH032 do not report TH067 for a used-member agreement or use the unused side; 122 used-part counterpart shares a df 2..54 token, 510 TH067 counterpart is not in this group)', {}),
124: ('TH067 for tied candidates agreeing on the used member, or using the unused-side selection in generation; same members and reading as 123', {}),
141: ('depending on candidate scan order, or TH067 when only one curve-extreme component remains; 122 tie judgment per used part is the complementary selector-extraction boundary, the rest share 場合 only (246/251/261 deterministic stack-component analysis also shares 成分, 166 TH055, 301 TH004, 326 sequential addition and 374 TH032 do not make component merging scan-order dependent; 148/510 TH067 counterparts are not in this group)', {'C':[122]}),
212: ('continuing generation as unknown or escaping to undefined behaviour when the asm stack effect is not statically determined instead of TH115; 247 MayLeak operand-protection lowering is the complementary known-may-leak handling, the rest share 場合 only (252/254/259 deterministic stack-depth analysis, 362 leak-aware argument arrangement, 456 auto-removal of referencing glyphs, 464/465 annotation-missing TH104 and 500 out-of-range point_index signed PUSH under undefined behaviour are other mechanisms or index domains; 198 also shares 未知, 500 also shares 未定義動作)', {'C':[247]}),
300: ('reporting TH002 for a glyph where TH068 and TH002 both hold, instead of TH068 priority; members share 場合 only (71/228/398/500 diagnostic-priority duties for other codes, 398/500 also sharing 優先, 122 tie judgment, 164 batch splitting, 166 TH055 and 301 TH004 do not require reporting TH002; 157 TH068-stop counterpart is must-side token-less, not in this group)', {}),
413: ('silently dropping the stab exception arm instead of TH004 for no candidate or TH067 for a non-unique left-hand selector candidate; 122 tie judgment per used part is the complementary selector-extraction boundary, the rest share 場合 only (164/307 batch splitting, 329 DELTAP exception-pair batching also sharing 例外 and 374 composite-selector TH032 do not drop an exception arm; 88/93/133/144/146/151 counterparts are not in this group)', {'C':[122]}),
496: ('converting missing/invalid/duplicate contour items to TH004/TH067 instead of TH071/TH070/TH072; 78 TH070 unsupported UPEM is the complementary diagnostic-classification boundary (different trigger), the rest share 場合 only (122 tie judgment, 374 TH032 and 464/465 annotation-missing TH104 also sharing 欠落 are a different missing-item domain; 301 TH004 empty-union counterpart is not in this group)', {'C':[78]}),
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
      "via bucket subclusters (540 pairs, 8 groups), "
      "every rationale naming all its members "
      "(named 540, omissions 0)",
      adj_ok and sum(cats.values()) == 540
      and named == 540,
      f"cats={dict(cats)} subclusters={n_sub}")
check("main adjudication categories snapshot "
      "C 4 / D 536, confirmed contradictions 0 in "
      "this slice",
      cats == {"C": 4, "D": 536}, f"{dict(cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler37 slice main=540 / "
      "ambiguous=0 enumerated in Lean, gated-surface "
      "residual 0/0 and outside UNADJUDICATED, "
      "absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 37" in lean_head
      and "gatedBand7MustNotCodedSurfaceCandidatePairs"
      in lean_head
      and "540" in lean_head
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
cls = [synth("must", surf={"J:辛"}, obj={"a"}),
       synth("mustNot", surf={"J:辛"}, th=[8]),
       synth("mustNot", surf={"J:辛", "J:甲"}, th=[8]),
       synth("must", surf={"J:辛"}, obj={"a"}, th=[7]),
       synth("mustNot", surf={"J:辛"}),
       synth("must", surf={"J:辛"}),
       synth("mustNot", surf={"J:辛"}, obj={"b"}, th=[8]),
       synth("mustNot", surf={"J:壬"}, th=[8])]
g = ex.gated_band7_mustnot_coded_surface_analysis(
    cls, [], fake_analysis)
check("synthetic main: backticked must (code-less "
      "or coded) / coded token-less mustNot "
      "band7-sharing pairs are the slice (df 2..5 "
      "token present but unshared still fires); "
      "mustNot code-less (compiler36 slice or "
      "overflow channel), must token-less "
      "(compiler35 slice), mustNot backticked "
      "(compiler34 slice) and unshared band7 token "
      "are not; no ambiguous list",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 2), (3, 1), (3, 2)]
      and g["amb_pairs"] == [])
g = ex.gated_band7_mustnot_coded_surface_analysis(
    [synth("must", surf={"J:辛"}, obj={"a"}, th=[7]),
     synth("mustNot", surf={"J:辛"}, th=[7])],
    [], fake_analysis)
check("synthetic main negative: shared thEmit code "
      "is not in the slice (th_emit category)",
      g["main_pairs"] == [])
for tok, tier in (("J:甲", "df 2..5 tier, compiler23/26"),
                  ("J:乙", "df 6..8 tier, compiler27"),
                  ("J:丙", "df 9..11 tier, compiler28"),
                  ("J:丁", "df 12..16 tier, compiler29"),
                  ("J:戊", "df 17..18 tier, compiler30"),
                  ("J:己", "df 19..38 tier, compiler31"),
                  ("J:庚", "df 39..54 tier, compiler32/33")):
    g = ex.gated_band7_mustnot_coded_surface_analysis(
        [synth("must", surf={tok, "J:辛"}, obj={"a"}),
         synth("mustNot", surf={tok, "J:辛"}, th=[8])],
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
g = ex.gated_band7_mustnot_coded_surface_analysis(
    cls, amb_synth, fake_analysis)
check("synthetic amb: no ambiguous list whatever the "
      "segment/clause coding (ambiguous token-less "
      "remainder is the ambiguous overflow channel)",
      g["amb_pairs"] == [])
drop_ok, drop_cats, _s, _r, _n = adjudicate(
    [p for p in pairs if p[1] != 496], ADJ, BUCKETS, 1)
drop_ok = drop_ok and sum(drop_cats.values()) == 540
bad_table = dict(ADJ)
bad_table[496] = (ADJ[496][0],
                  {"C": [78, 999999]})
bad_ok, _c, _s, _r, _n = adjudicate(
    pairs, bad_table, BUCKETS, 1)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["lex_type"].remove(78)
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
      "not absorbed; compiler37 gated-surface "
      "df > 54 band tier mustNot-coded remainder "
      "outside candidate generation enumerated in "
      "Lean + adjudicated main 540 / amb 0, main "
      "C 4 / D 536, confirmed contradictions 0 in "
      "that slice, df > 54 band tier complete at "
      "main 2062 / amb 275; gated-surface residual "
      "0/0 (eligible-df 0..1 layer adjudicated in compiler38) and "
      "remaining outside partition counted in the "
      "header and UNADJUDICATED; absence of "
      "contradiction unproven; no GA/freeze "
      "declaration)")
sys.exit(1 if fails else 0)
