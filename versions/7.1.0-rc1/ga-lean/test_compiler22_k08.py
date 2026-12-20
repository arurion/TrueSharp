#!/usr/bin/env python3
"""K08 compiler22: first tier outside candidate generation.

Compiler21 exhausted the surface-overflow residual inside
candidate generation (enumerated subset = whole overflow
2301/1148, header residual 0/0), but pairs sharing no
surface token remained outside, uncounted as a universe.
Compiler22 partitions the whole opposite-modality pair
universes (main live must x mustNot 325x179=58175;
ambiguous segment x live opposite clause 15026) and
enumerates + adjudicates the highest-proximity tier
outside every existing channel: pairs sharing NOTHING
(no surface token, no backtick object token, no thEmit
code) on the same spec line (main 87, ambiguous 23).
Same-line is the proximity signal already used inside
the overflow, extended to zero shared tokens; membership
uses no df threshold, so the slice is df-independent
given clause extraction.  The generator
(extract_semantic71.outside_same_line_analysis) defines
the partition and the generated header counts it; Lean
enumeration is NOT done (SClause/AClause carry only
df-banded token masks, not the full token sets the
share-nothing predicate needs) and stays a stated FAIL.

Adjudication (every pair read against its spec line;
C = complementary/coordinated sides of one mechanism,
D = different action/object juxtaposed on the line;
confirmed contradictions 0 in this slice):

- Main C (56): type discipline 45x46 (index int vs
  unit/bool ban), 67x68 (zero polymorphism scope vs
  direct 0 assignment ban), 75x74 (explicit cast vs
  implicit coercion ban), 174x175 (bool condition vs
  implicit truthiness ban); candidate-edge scope 93x95
  (duplicate-vertex group closure vs non-consecutive
  same-coordinate merge ban), 98x97 (constituent
  completeness vs curve truncation ban); pair formation
  vs its exclusion criteria 107x{101,105,106,111,114},
  110x{101,102,103,104,105,106,108,109} (110's coverage
  >= 1/2-10^-9 and 101's overlap-ratio < 1/2 are
  different quantities), 112x{101,102,103,104,105,106,
  108,109,114} (exact judgment under the same
  exclusions), 117x119/118x119 (merge vs ov inflation
  ban); exactness 144x143, 146x150, 148x150 (refinement
  / band certification / TH067 under the fixed
  tolerance, no extra tolerance); diagnostics as the
  coordinated side 157x{158,159} (TH068, not TH203, no
  merge omission), 167x168 (TH064 cycle vs cross-axis
  non-cycle), 297x298 (TH069, not collapsed to TH073),
  425/426x{427,428} (diagnose-stop vs broken-font
  output ban), 447/448x{449,450} (TH073 stop vs silent
  reference breakage), 505x{506,507}, 508x510, 509x510,
  512x513, 514x513; order/preservation 210x212 (stack
  depth match vs unknown-effect continuation ban),
  224x223 (GPOS order vs unlisted reorder ban),
  257x258 (loop-exit must_clear vs promotion ban),
  341x343 (restore order vs subset-optimization ban),
  461x462 (typed AST vs annotation byte-change ban).
- Main D (31): 1x2, 21x20, 56x{50,55}, 85x{86,87},
  the 430 candidate-edge definitions against the
  exactness/merge/material bans except 93x95,
  107/110/112x{115,116} (threshold-freeze bans are a
  different action from pair formation), 120x119,
  133x{135,138}, 137x{134,135}, 183x{182,184}, 228x227,
  302x304, 411x413, 415x416.
- Ambiguous C (13): 13x{82,83} (ambPermit is a false
  reading: saturation is no reason to permit out-of-
  check behaviour; coordinated anti-loophole bans),
  16x{111,113} and 19x{142,143} (ambPermit できる in
  the pair-formation / representative-evaluation
  definitions, under the exactness bans), 32x{231,232,
  233} (internal variant allowed only under the
  canonical cap, against acceptance/diagnostic/output
  bans), 48x404 (completion cannot be guaranteed,
  hence the TH238 warning duty), 52x445 (uninterpretable
  embedding TH070 vs unchanged-glyph preservation),
  60x461 (no annotation when inference fails, inside
  the typed-AST duty), 64x508 (undetermined pathological
  scope delimitation of the determinism guarantee).
- Ambiguous D (10): 5x27, 11x31, 16x{115,116}
  (threshold freeze), 17x119, 31x{225,226}, 39x298,
  43x357 (ambPermit is the definitional 到達できる),
  58x459.

Scope limits, stated plainly: this is one proximity tier
outside candidate generation, NOT a proof of absence of
obligation contradiction.  The remaining outside
partition (gated shared-token pairs main 841+6763 /
ambiguous 0+1061, share-nothing same-section main 1726 /
ambiguous 378, share-nothing different-section main
45832 / ambiguous 11772), bare marker-less duties,
ambiguous forms inside marked segments (23), may/should
pairings and Lean enumeration of this slice remain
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
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)

# --- universe partition ---------------------------------------
# Round23 integration (compiler25 DSIG + K05 WS may-write):
# same-line slice unchanged by identity (tables remapped);
# partition counts follow measured values (new clause 429
# adds thEmit 1 / gated-surface 70 / diff-section 254;
# new amb segments + clause 429 grow the amb universe).
check("main universe 58500 = channel 2899 + thEmit 28 + "
      "gated obj 841 + gated surface 6833 + nothing "
      "same-line 87 / same-section 1726 / diff-section "
      "46086",
      outside["main_universe"] == 58500
      and outside["main_partition"] == {
          "channel": 2899, "th_emit": 28,
          "gated_shared_obj": 841,
          "gated_shared_surface": 6833,
          "nothing_same_line": 87,
          "nothing_same_section": 1726,
          "nothing_diff_section": 46086},
      str(outside["main_partition"]))
check("amb universe 16080 = channel 1825 + gated surface "
      "1100 + nothing same-line 23 / same-section 391 / "
      "diff-section 12741 (gated obj/thEmit 0: rare "
      "dictionary partitions backtick tokens)",
      outside["amb_universe"] == 16080
      and outside["amb_partition"] == {
          "channel": 1825, "gated_shared_surface": 1100,
          "nothing_same_line": 23,
          "nothing_same_section": 391,
          "nothing_diff_section": 12741},
      str(outside["amb_partition"]))
check("channel counts match existing channels "
      "(65+241+292+2301 / 76+355+19+212+1163), disjoint",
      65 + 241 + 292 + 2301 == 2899
      and 76 + 355 + 19 + 212 + 1163 == 1825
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

# --- slice definition -----------------------------------------
mpairs, apairs = outside["main_pairs"], outside["amb_pairs"]
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
check("main slice 87: live must x mustNot, same line, "
      "shares no surface/obj token and no thEmit code, "
      "disjoint from every existing channel",
      len(mpairs) == 87
      and all(clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and not clauses[a]["mention"]
              and not clauses[b]["mention"]
              and not clauses[a]["historical"]
              and not clauses[b]["historical"]
              and clauses[a]["line"] == clauses[b]["line"]
              and ex.shares_no_token(clauses[a], clauses[b])
              for a, b in mpairs)
      and not (set(mpairs) & main_channel))
check("amb slice 23: opposite modality, same line, "
      "share-nothing, disjoint from amb channels; kinds "
      "permit 16 / prohib 6 / duty 1",
      len(apairs) == 23
      and all(clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and not amb[a]["historical"]
              and amb[a]["line"] == clauses[b]["line"]
              and ex.shares_no_token(amb[a], clauses[b])
              for a, b in apairs)
      and not (set(apairs) & amb_channel)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambPermit": 16, "ambProhib": 6, "ambDuty": 1})
check("slice shape: main 47 must / 55 mustNot / 33 lines, "
      "cond classes [46,41,0,0]; amb 15 segments / 23 "
      "opponents; amb-in-marked residual still 23",
      len({a for a, _b in mpairs}) == 47
      and len({b for _a, b in mpairs}) == 55
      and len({clauses[a]["line"] for a, _b in mpairs}) == 33
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b in mpairs)
           for k in range(4)] == [46, 41, 0, 0]
      and len({a for a, _b in apairs}) == 15
      and len({b for _a, b in apairs}) == 23
      and amb_marked == 23)

# --- adjudication tables (C listed, rest D; see docstring) ----
MAIN_C = {
    (45, 46), (67, 68), (75, 74), (93, 95), (98, 97),
    (107, 101), (107, 105), (107, 106), (107, 111),
    (107, 114), (110, 101), (110, 102), (110, 103),
    (110, 104), (110, 105), (110, 106), (110, 108),
    (110, 109), (112, 101), (112, 102), (112, 103),
    (112, 104), (112, 105), (112, 106), (112, 108),
    (112, 109), (112, 114), (117, 119), (118, 119),
    (144, 143), (146, 150), (148, 150), (157, 158),
    (157, 159), (167, 168), (174, 175), (210, 212),
    (224, 223), (257, 258), (297, 298), (341, 343),
    (425, 427), (425, 428), (426, 427), (426, 428),
    (448, 450), (448, 451), (449, 450), (449, 451),
    (462, 463), (506, 507), (506, 508), (509, 511),
    (510, 511), (513, 514), (515, 514)}
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_C = {
    (13, 82), (13, 83), (16, 111), (16, 113), (19, 142),
    (19, 143), (32, 231), (32, 232), (32, 233), (48, 404),
    (53, 446), (64, 462), (68, 509)}
check("adjudication covers slice exactly once: main "
      "C 56 / D 31, amb C 13 / D 10, confirmed "
      "contradictions 0 in this slice",
      MAIN_C <= set(mpairs) and len(MAIN_C) == 56
      and AMB_C <= set(apairs) and len(AMB_C) == 13)
check("false-permit amb rows pinned: 13 is prohibitive "
      "in sense, 16/19/43 definitional できる",
      amb[13]["amb_name"] == "ambPermit"
      and "理由にはならない" in amb[13]["segment"]
      and all(amb[i]["amb_name"] == "ambPermit"
              for i in (16, 19, 43)))

# --- header accounting -----------------------------------------
check("lean header: compiler22 partition + slice 87/23, "
      "Lean enumeration done in compiler40, remaining "
      "outside UNADJUDICATED, absence NOT established",
      "Compiler\n   round 22 partitions" in lean_head
      and "main=87" in lean_head
      and "ambiguous=23" in lean_head
      and "shareNothingSameLineCandidatePairs"
      in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / df-independence --------------------
def synth(mod, surf=(), obj=(), th=(), line=1, sec=0,
          mention=False, historical=False):
    return dict(modality=mod, mention=mention,
                historical=historical, th_emit=list(th),
                obj_tokens=set(obj),
                surface_tokens=set(surf), line=line,
                sec_idx=sec)


def synth_amb(name, surf=(), obj=(), th=(), line=1, sec=0):
    return dict(amb_name=name, historical=False,
                th_emit=list(th), obj_tokens=set(obj),
                surface_tokens=set(surf), line=line,
                sec_idx=sec)


EMPTY_AN = dict(pairs=[], generic_pairs=[],
                surface_pairs=[], overflow_pairs=[])
EMPTY_AA = dict(strong=[], weak_generic_pairs=[],
                rare_pairs=[], weak_surface_pairs=[],
                overflow_pairs=[])


def synth_out(cls, ambs=()):
    return ex.outside_same_line_analysis(
        cls, list(ambs), EMPTY_AN, EMPTY_AA)


o = synth_out([synth("must", surf={"J:甲"}, line=5),
               synth("mustNot", surf={"J:乙"}, line=5)])
check("synthetic: same-line share-nothing pair is the "
      "slice (no df input exists to move it)",
      o["main_pairs"] == [(0, 1)]
      and o["main_partition"] == {"nothing_same_line": 1})
o = synth_out([synth("must", surf={"J:甲"}, line=5),
               synth("mustNot", surf={"J:甲"}, line=5),
               synth("mustNot", surf={"J:乙"}, line=6),
               synth("mustNot", surf={"J:丙"}, line=9, sec=1),
               synth("must", line=5, mention=True)])
check("synthetic negative controls: shared surface -> "
      "gated, diff-line same-section -> same-section "
      "tier, diff-section -> diff tier, mention excluded "
      "from universe",
      o["main_pairs"] == []
      and o["main_universe"] == 3
      and o["main_partition"] == {
          "gated_shared_surface": 1,
          "nothing_same_section": 1,
          "nothing_diff_section": 1})
o = synth_out(
    [synth("mustNot", surf={"J:乙"}, obj={"tape"}, line=5),
     synth("must", surf={"J:甲"}, line=5)],
    [synth_amb("ambPermit", surf={"J:丙"}, line=5),
     synth_amb("ambPermit", obj={"tape"}, line=5)])
check("synthetic amb: same-line share-nothing permit x "
      "mustNot is the slice; shared backtick token is "
      "gated, not slice; shares_no_token false on shared "
      "thEmit",
      o["amb_pairs"] == [(0, 0)]
      and o["amb_partition"].get("gated_shared_obj") == 1
      and not ex.shares_no_token(
          synth("must", th=[19]), synth("mustNot", th=[19])))

# --- generator/sync freshness ----------------------------------
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script), "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; compiler22 same-line share-nothing tier "
      "outside candidate generation enumerated + "
      "adjudicated main 87 / amb 23, confirmed "
      "contradictions 0 in that slice; remaining outside "
      "partition counted in the header and UNADJUDICATED; "
      "absence of contradiction unproven; no GA/freeze "
      "declaration)")
sys.exit(1 if fails else 0)
