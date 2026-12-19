#!/usr/bin/env python3
"""K08 compiler23: second tier outside candidate generation.

Compiler22 partitioned the whole opposite-modality pair
universes and adjudicated the same-line share-nothing tier
(main 87 / ambiguous 23).  Compiler23 adjudicates the next
tier named in the morning integration report: the slice of
the gated shared-surface category (main 6763 / ambiguous
1067) that the surface / weak-surface channels drop ONLY
on the token-less gate -- both sides carry a backtick
object token, no backtick token and no thEmit code is
shared, and a df 2..5 surface token is shared.  Main pairs
are code-less on both sides, as the main surface channel
requires (67 pairs); ambiguous pairs follow the
weak-surface channel, whose clause side may be coded (85
pairs; 84 at the start of this round, +1 from a parallel
K05 spec edit during the round -- new amb segment 59,
the raw-asm no-write proof, whose gated pair 59x424
shares only ジャンプ with the tz zero-init ban: D.
The same edit shifted amb indices >= 59 by one and
added weak-surface +3 / overflow +4 pairs for amb 59,
all D by the same generic-word reading (証明/呼出/
Storage/スロット); remapping the older amb adjudication
tables by identity is owed at integration, see
reports/compiler23-k08.md).  Unlike the compiler22 slice this one is
enumerated in Lean (gatedSurfaceCandidatePairs /
ambGatedSurfaceCandidatePairs): the clause rows already
carry objTokenCount, the df 2..5 surface mask and the
specific/generic/rare token lists.  Candidate generation
itself is unchanged; the slice is a separate list, not
merged into the surface channels.  Membership is
df-boundary dependent like the surface channel (a shared
token crossing df 5 -> 6 moves the pair into the gated
residual main 6696 / ambiguous 982, UNADJUDICATED).

Adjudication (every pair read against its spec segments;
C = complementary/coordinated sides of one mechanism,
D = different action/object sharing only the surface
word; confirmed contradictions 0 in this slice):

- Main C (15): 36x33 (static resolution: raw_pt argument
  compile-time constant vs meta-objects kept out of
  runtime memory), 164x330 / 331x163 (254-vertex batch
  split vs inline displacement push ban, temp-slot
  pre-store; the two segments each carry both a MUST and
  a MUST NOT row), 209x126 (member/index/call fitness
  checked semantically vs alias binding not judged as
  pair-whole use), 215x24 (user-function call statements
  vs protected-identifier declaration ban), 215x382
  (geometric rule call statements vs direct-geometry ban
  in composite glyphs), 247x330 (MayLeakAsm operand-save
  lowering vs SHPIX inline-push ban), 293x443/444
  (Standalone fixed header values vs Modify ban on
  overwriting with Standalone fixed values; 443/444 are
  duplicate rows of one segment), 332x344 / 342x344
  (shadow-slot allocation and glyph-entry restore vs
  asm-around shadow save/restore ban), 361x417
  (argument scratch protection vs scratch non-overlap),
  399x187 / 411x187 (property RHS constant-type
  validation vs name resolution not omitted in property
  positions), 418x226 (Standalone section 5.2 incl. GPOS
  auto-generation maintained vs Modify GPOS/GSUB
  preservation).
- Main D (52): the rest; the shared word is generic
  (明示/末尾/定義関数/単独/標準/初期化/先行/直接/上書/
  定数/後方・ジャンプ/フラグ/プロパティ etc.) and the
  actions/objects differ, e.g. 391x424 / 525x424
  (forward-branch shift helper vs tz zero-init not
  replaced by a backward-jump loop), 319x443/444
  (RestoreDefaultGS overwrite protection vs metadata
  overwrite ban), 455x226 (conditional auto-remove vs
  GPOS preservation).
- Ambiguous C (8): 11x23 (string literal not a general
  expression vs identifiers lexed as general Ident),
  11x399 (same vs property accepting a general Expr with
  constant bool RHS), 22x209 (duplicate-identifier TH011
  vs semantic-phase fitness validation), 34x350 (tokens
  preceding-only reference vs shadowing ban), 46x267
  (pure computation allowed in composite glyphs vs
  geometry-selector ban in top-level declarations),
  47x506 (truncation-driven recommendation vs truncation
  not treated as normal completion), 54x455 (partial
  removal ban TH073 vs conditional auto-remove only when
  every cause is replace), 56x445 (existing instructions
  remaining need a reference proof vs unchanged-glyph
  preservation).
- Ambiguous D (77): the rest, dominated by generic
  shared words (許容 12, 上限/複数/先行/記述/命令列/検査
  5-6 each, フェーズ/内側/経路 4 each); e.g. the 許容
  permissions (comment/string/literal/interpolation/
  post-name/mode-conflict) against the tape-index and
  composite-geometry bans, and amb 62 (the K05 residual
  list of uncheckable shapes) against stack/storage/
  anchor duties.  Note amb 52/54/56/62 are ambProhib
  false readings: できない there is inability
  (uninterpretable embedding / unresolvable cause /
  unprovable reference / uncheckable shape), in substance
  diagnostic duties, pinned below.

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence of
obligation contradiction.  The remaining outside
partition (gated shared-backtick main 841 / ambiguous 0,
gated shared-surface residual main 6696 / ambiguous 982,
share-nothing same-section main 1726 / ambiguous 381,
share-nothing different-section main 45832 / ambiguous
11935), bare marker-less duties, ambiguous forms inside
marked segments (23), may/should pairings and Lean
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
_ch, _secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
outside = ex.outside_same_line_analysis(
    clauses, amb, analysis, amb_an)
gated = ex.gated_surface_analysis(clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:14000]
sdf = analysis["sdf"]
mpairs = [(a, b) for a, b, _t in gated["main_pairs"]]
apairs = [(a, b) for a, b, _t in gated["amb_pairs"]]

# --- slice definition -----------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
check("main slice 67: code-less must x mustNot, both sides "
      "backticked, no shared backtick token, shared df 2..5 "
      "surface token, disjoint from every existing channel",
      len(mpairs) == 67
      and all(ex.codeless_eligible(clauses[a])
              and ex.codeless_eligible(clauses[b])
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and clauses[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and not (clauses[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and toks
              and all(2 <= sdf[t] <= 5 for t in toks)
              for (a, b), (_a, _b, toks)
              in zip(mpairs, gated["main_pairs"]))
      and not (set(mpairs) & main_channel))
check("amb slice 85: opposite modality, both sides "
      "backticked, no shared backtick token or thEmit code, "
      "shared df 2..5 surface token, disjoint from amb "
      "channels; kinds prohib 48 / permit 27 / should 7 / "
      "duty 3",
      len(apairs) == 85
      and all(not amb[a]["historical"]
              and clauses[b]["modality"]
              == ex.AMB_OPPOSITE[amb[a]["amb_name"]]
              and not clauses[b]["mention"]
              and not clauses[b]["historical"]
              and amb[a]["obj_tokens"]
              and clauses[b]["obj_tokens"]
              and not (amb[a]["obj_tokens"]
                       & clauses[b]["obj_tokens"])
              and not (set(amb[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and toks
              and all(2 <= sdf[t] <= 5 for t in toks)
              for (a, b), (_a, _b, toks)
              in zip(apairs, gated["amb_pairs"]))
      and not (set(apairs) & amb_channel)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b in apairs)
      == {"ambProhib": 48, "ambPermit": 27,
          "ambShould": 7, "ambDuty": 3})
check("slice is inside the gated shared-surface category; "
      "residual main 6763-67=6696 / amb 1067-85=982 stays "
      "UNADJUDICATED; channel counts unchanged "
      "(65+241+292+2301 / 75+355+18+199+1152)",
      outside["main_partition"]["gated_shared_surface"]
      == 6763
      and outside["amb_partition"]["gated_shared_surface"]
      == 1067
      and 6763 - len(mpairs) == 6696
      and 1067 - len(apairs) == 982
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
      == (75, 355, 18, 199, 1152))
check("slice shape: main 50 must / 24 mustNot, cond "
      "classes [30,27,9,1], same-line 0, same-section 4, "
      "boundary-dependent 30; amb 29 segments / 61 "
      "opponents (40 coded), cond [26,45,8,6], same-line "
      "1, boundary-dependent 23; amb-in-marked still 23",
      len({a for a, _b in mpairs}) == 50
      and len({b for _a, b in mpairs}) == 24
      and [sum(ex.cond_overlap_class(clauses[a], clauses[b])
               == k for a, b in mpairs)
           for k in range(4)] == [30, 27, 9, 1]
      and sum(clauses[a]["line"] == clauses[b]["line"]
              for a, b in mpairs) == 0
      and sum(clauses[a]["sec_idx"] == clauses[b]["sec_idx"]
              for a, b in mpairs) == 4
      and sum(all(sdf[t] in (2, 5) for t in toks)
              for _a, _b, toks in gated["main_pairs"]) == 30
      and len({a for a, _b in apairs}) == 29
      and len({b for _a, b in apairs}) == 61
      and sum(bool(clauses[b]["th_emit"]
                   or clauses[b]["th_mention"])
              for _a, b in apairs) == 40
      and [sum(ex.cond_overlap_class(amb[a], clauses[b])
               == k for a, b in apairs)
           for k in range(4)] == [26, 45, 8, 6]
      and sum(amb[a]["line"] == clauses[b]["line"]
              for a, b in apairs) == 1
      and sum(all(sdf[t] in (2, 5) for t in toks)
              for _a, _b, toks in gated["amb_pairs"]) == 23
      and amb_marked == 23)


# --- Lean enumeration matches Python ---------------------------
def lean_pairs(name):
    m = re.search(r"\b" + name + r" = \[(.*?)\] := by",
                  lean, re.S)
    return [(int(a), int(b)) for a, b in
            re.findall(r"\((\d+), (\d+)\)", m.group(1))]


check("Lean gatedSurfaceCandidatePairs / "
      "ambGatedSurfaceCandidatePairs literals equal the "
      "Python slice pair-for-pair, in order",
      lean_pairs("gatedSurfaceCandidatePairs") == mpairs
      and lean_pairs("ambGatedSurfaceCandidatePairs")
      == apairs)

# --- adjudication tables (C listed, rest D; see docstring) ----
MAIN_C = {
    (36, 33), (164, 330), (209, 126), (215, 24),
    (215, 382), (247, 330), (293, 443), (293, 444),
    (331, 163), (332, 344), (342, 344), (361, 417),
    (399, 187), (411, 187), (418, 226)}
AMB_C = {
    (11, 23), (11, 399), (22, 209), (34, 350), (46, 267),
    (47, 506), (54, 455), (56, 445)}
check("adjudication covers slice exactly once: main "
      "C 15 / D 52, amb C 8 / D 77, confirmed "
      "contradictions 0 in this slice",
      MAIN_C <= set(mpairs) and len(MAIN_C) == 15
      and AMB_C <= set(apairs) and len(AMB_C) == 8)
check("false-prohib amb rows pinned: 52/54/56/63 are "
      "ambProhib inability readings (diagnostic duties), "
      "17/35 definitional/recommendation forms",
      all(amb[i]["amb_name"] == "ambProhib"
          for i in (52, 54, 56, 63))
      and "解釈できない" in amb[52]["segment"]
      and "解消できない" in amb[54]["segment"]
      and "証明ができない" in amb[56]["segment"]
      and amb[17]["amb_name"] == "ambDuty"
      and amb[35]["amb_name"] == "ambShould")

# --- header accounting -----------------------------------------
check("lean header: compiler23 slice main=67 / "
      "ambiguous=85 enumerated in Lean, gated residual "
      "6696/982 and remaining outside UNADJUDICATED, "
      "absence NOT established, no sorry/axiom/"
      "native_decide",
      "round 23 enumerates" in lean_head
      and "gatedSurfaceCandidatePairs (main=\n   67)"
      in lean_head
      and "ambGatedSurfaceCandidatePairs (ambiguous=\n   85)"
      in lean_head
      and "6696" in lean_head and "982" in lean_head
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


def synth_amb(name, surf=(), obj=(), th=()):
    return dict(amb_name=name, historical=False,
                th_emit=list(th), obj_tokens=set(obj),
                surface_tokens=set(surf))


cls = [synth("must", surf={"J:甲"}, obj={"a"}),
       synth("mustNot", surf={"J:甲"}, obj={"b"}),
       synth("mustNot", surf={"J:甲"}),
       synth("mustNot", surf={"J:甲"}, obj={"a"}),
       synth("mustNot", surf={"J:乙"}, obj={"c"}),
       synth("mustNot", surf={"J:甲"}, obj={"e"}, th=[7])]
g = ex.gated_surface_analysis(
    cls, [], dict(eligible=[0, 1, 2, 3, 4],
                  surface=["J:甲"]))
check("synthetic main: both-backticked shared df-token "
      "pair is the slice; token-less side, shared backtick "
      "token and non-dictionary surface word are not",
      [(a, b) for a, b, _t in g["main_pairs"]] == [(0, 1)])
g = ex.gated_surface_analysis(
    cls,
    [synth_amb("ambPermit", surf={"J:甲"}, obj={"d"}),
     synth_amb("ambPermit", surf={"J:甲"}, obj={"d"},
               th=[7]),
     synth_amb("ambPermit", surf={"J:甲"})],
    dict(eligible=[0, 1, 2, 3, 4, 5], surface=["J:甲"]))
check("synthetic amb: both-backticked permit x mustNot "
      "pairs are the slice (coded clause side allowed); "
      "shared thEmit code and token-less segment are not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 1), (0, 3), (0, 5), (1, 1), (1, 3)])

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
      "absorbed; compiler23 gated-surface tier outside "
      "candidate generation enumerated in Lean + "
      "adjudicated main 67 / amb 85, confirmed "
      "contradictions 0 in that slice; gated residual "
      "6696/982 and remaining outside partition counted "
      "in the header and UNADJUDICATED; absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
