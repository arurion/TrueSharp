#!/usr/bin/env python3
"""K08 round 9: marker-less prohibition promotion +
ambiguous-form candidate layer.

Round 7 left marker-less duties and ambiguous forms outside
candidate generation.  This test pins the round-9 extension
of extract_semantic71.py (reports/round9-k08.md):

- Lexicon promotion: してはならない/してはならず widened to
  the general てはならない/てはならず and the continuative
  禁止され、 added.  27 new mustNot clauses (492 -> 519);
  diagnostic-code candidates 10 -> 16 (adjudicated in
  test_k08_round4_semantic.py), specific pairs unchanged
  (65), generic 225 -> 241 and surface 259 -> 291 (gained
  pairs adjudicated in test_k08_round7_k08.py; 6 surface
  pairs left the channel when their shared token crossed
  the df bound, recorded there, not silently dropped).
- Ambiguous-form layer: marker-less segments carrying
  できない/許容/認める/できる/ものとする/推奨-type forms
  are inventoried as ambClausesS (62) WITHOUT merging them
  into must/mustNot/may/should counts, and strong-channel
  candidate pairs (opposite main modality sharing a
  specific token or a thEmit code, 65) are enumerated as
  ambCandidatePairs and adjudicated below.  Ambiguous
  pairs sharing only a generic (218) or surface (169)
  token were a counted residual in round 9, enumerated
  and adjudicated in round 10; pairs sharing
  nothing, plain する/とする marker-less duties, and
  ambiguous forms inside already-marked segments (22)
  remain outside candidate generation.

Generated from the round-8 integration spec snapshot
(4a29c08c...); at round-9 integration both tables were
regenerated from the final spec (cc3ac06c...), differing
only in the spec-hash line, so candidate sets are identical
to the adjudicated sets (no new candidates) and snapshots
needed no change (reports/round9.md).  Candidate
generation + adjudication, NOT a proof of absence of
contradiction.  No GA/freeze/completion claim.

Adjudication partition format, keyed by amb clause index:
(rationale, {"C": [...], "S": [...]}) over main clause
indices, C = complementary, S = scope-disjoint, remaining
main clauses D = different action (shared token/code
only).  The rationale must cover the D rest.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")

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
amb, amb_in_marked, amb_in_mention = ex.extract_ambiguous(spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()

# --- lexicon promotion snapshots -------------------------------
mods = collections.Counter(c["modality"] for c in clauses)
# Round23 integration (compiler25 DSIG TH070 + K05 WS
# may-write): coded mustNot clause inserted at 429
# (526 -> 527, old 429..525 +1) and amb segments inserted
# at 49/61/62 with old 63 edited into 66 (67 -> 70);
# tables remapped by identity, pins follow measured
# values, genuinely new pairs adjudicated in their
# channel suites (reports/compiler25-k08-integration.md).
check("clauses 527 (must 326 / mustNot 182 / may 12 / "
      "should 6 / shouldNot 1)",
      len(clauses) == 527 and mods == {
          "must": 326, "mustNot": 182, "may": 12,
          "should": 6, "shouldNot": 1}, str(dict(mods)))
check("diagnostic candidates 17 codes (TH070 added: DSIG mustNot 429 x must 513)",
      ex.candidates(clauses) == [4, 9, 19, 25, 32, 41, 64, 67,
                                 68, 70, 74, 104, 111, 112, 113,
                                 116, 203],
      str(ex.candidates(clauses)))
check("pair channels specific 65 / generic 241 / surface 292",
      len(analysis["pairs"]) == 65
      and len(analysis["generic_pairs"]) == 241
      and len(analysis["surface_pairs"]) == 292)
check("promoted forms are single mustNot markers",
      [m for _s, _e, m, _t in
       ex.markers_in("同座標頂点同士を引き裂いてはならない")]
      == ["mustNot"]
      and [m for _s, _e, m, _t in
           ex.markers_in("再代入は禁止され、違反時は止める")]
      == ["mustNot"]
      and [m for _s, _e, m, _t in
           ex.markers_in("省略してはならない")]
      == ["mustNot"]
      and [m for _s, _e, m, _t in
           ex.markers_in("扱ってはならず、すべて止める")]
      == ["mustNot"])

# --- ambiguous inventory snapshots -----------------------------
amb_counts = collections.Counter(a["amb_name"] for a in amb)
check("ambClausesS 70 (ambProhib 24 / ambPermit 34 / "
      "ambDuty 5 / ambShould 7), none historical",
      len(amb) == 70 and amb_counts == {
          "ambProhib": 24, "ambPermit": 34,
          "ambDuty": 5, "ambShould": 7}
      and not any(a["historical"] for a in amb),
      str(dict(amb_counts)))
check("ambiguous forms in marked segments 23 / in 1.2 0 "
      "(outside this layer, stated residual)",
      amb_in_marked == 23 and amb_in_mention == 0)
check("amb segments carry no main marker (disjoint layer)",
      all(not ex.markers_in(a["segment"]) for a in amb))
check("strong amb pairs 76, weak generic 355 / "
      "surface 212 (enumerated+adjudicated round 10; 217 at compiler25, 5 amb62 pairs moved to the compiler23 gated amb slice by the parallel compiler26 K05 spec edit)",
      len(amb_an["strong"]) == 76
      and amb_an["weak_generic"] == 355
      and amb_an["weak_surface"] == 212,
      f"strong={len(amb_an['strong'])}")
check("strong pairs share specific token or thEmit code, "
      "opposite modality",
      all((ss or st)
          and clauses[ci]["modality"]
          == ex.AMB_OPPOSITE[amb[ai]["amb_name"]]
          for ai, ci, ss, st in amb_an["strong"]))

# --- Lean rows / pairs verbatim --------------------------------
STR = r'"((?:[^"\\]|\\.)*)"'
amb_row_re = re.compile(
    r"⟨(\d+), (?:none|\(some \d+\)), (\d+), (\d+), "
    r"(?:true|false), (?:true|false), \d+, "
    r"\[([0-9, ]*)\], \[[0-9, ]*\], " + STR +
    r", \d+, \d+, \d+, \[[0-9, ]*\], \[([0-9, ]*)\], "
    r"\[[0-9, ]*\], \[[0-9, ]*\], \d+, \d+, (\d+), \d+⟩")  # +compiler38 mask field


def nums(s):
    return [int(x) for x in s.split(",") if x.strip()]


amb_lean_src = lean.split("def ambClausesS")[1] \
    .split("theorem ambClausesS_length")[0]
lean_amb = [(int(m.group(1)), int(m.group(2)), int(m.group(3)),
             nums(m.group(4)), nums(m.group(6)),
             int(m.group(7)))
            for m in amb_row_re.finditer(amb_lean_src)]
want_amb = [(i, a["line"], a["amb_kind"], a["th_emit"],
             a["specific_obj_token_ids"],
             len(a["obj_tokens"]))
            for i, a in enumerate(amb)]
check("lean amb rows == inventory (idx/line/kind/thEmit/"
      "specific ids/objTokenCount)",
      lean_amb == want_amb,
      f"lean={len(lean_amb)} amb={len(want_amb)}")
lean_pairs = [(int(a), int(b)) for a, b in re.findall(
    r"\((\d+), (\d+)\)",
    lean.split("ambCandidatePairs_eq")[1].split("]")[0])]
check("lean ambCandidatePairs_eq lists same pairs",
      lean_pairs == [(a, b) for a, b, _s, _t in amb_an["strong"]],
      f"lean={len(lean_pairs)}")
check("ambKindNames + ambConflictPair in lean, no sorry",
      "ambKindNames" in lean and "ambConflictPair" in lean
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- strong-pair adjudication (round 9) ------------------------
# Human adjudication of all 65 strong ambiguous pairs,
# grouped by amb clause (17 groups); compiler round 7
# (reports/compiler7-k08.md) adds amb 53 (the keep-append
# retained-FDEF-ID overlap / unprovable-ID TH073 fragment
# of 5.7.6.1(i), classified ambProhib via 証明できない):
# 10 new strong pairs sharing FDEF, adjudicated in the
# new group below (75 pairs, 18 groups).  Clause indices
# >= 451 remapped +2, amb indices >= 53 remapped +1.  A
# parallel compiler-7 edit added amb 54 (partial-removal
# ban) and clauses at 453 (keys/named remapped again);
# strong pairs unchanged.  Compiler10 (reports/
# compiler10-k08.md): the 5.7.6.4 conditional-global-write
# edit adds amb 59/62 (untrackable final-value writes
# accepted as before / limitation list, both ambProhib via
# 追跡できない); clauses stay 526, strong pairs stay 75
# with no new pair, amb indices >= 59 remapped by identity
# (59->60, 60->61, 61->63, 62->64, 63->65).
# None is a confirmed
# contradiction; absence is not proven.  Several amb
# segments are not deontic at all on reading (inability
# statement, definition, note recommendation); that is
# recorded in the rationale, not used to drop the pair.
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    1: ("whitespace outside strings/comments is not "
        "recognized, TH001; TH001 emit duties are "
        "complementary", {"C": [19, 32]}),
    4: ("non-ASCII not recognized as identifier/operator, "
        "TH001; TH001 emit duties are complementary",
        {"C": [19, 32]}),
    9: ("signed-minimum literal forms are permitted, other "
        "forms TH049; mustNot rows forbid emitting TH049 "
        "from out-of-mandatory-range analysis, complementary "
        "scope", {"C": [80, 81]}),
    11: ("strings are declaration-argument only, not usable "
         "in general expressions/asm; duties share only "
         "glyph/metrics/kerning/compose tokens (ConstExpr, "
         "priority, prep table, GPOS, .notdef, GlyphID, "
         "header, stab placement, name resolution), "
         "different actions", {}),
    12: ("zero-polymorphic form satisfies unit expectation "
         "in the ConstExpr table (ものとする); compose "
         "prohibitions are different actions (the assignment "
         "carve-out is 3.4.2, adjudicated in the surface "
         "channel, clause 68)", {}),
    21: ("same-axis chain interpolation is permitted; "
         "same-vertex/same-axis duplicate-constraint TH068 "
         "and cross-axis not-TH064 are scope-disjoint cases, "
         "when-delta + InterpolateBetween legality is "
         "complementary permission",
         {"C": [87], "S": [86, 168]}),
    25: ("v40 subpixel smoothing can be maintained (ability/"
         "note, incl. stab/ShiftY ignored on v40); MDAP/MIRP "
         "suppression and prep ShiftY prohibition are "
         "different actions", {}),
    27: ("GlyphMember accepts AssignStmt/StabBlock/AsmBlock "
         "and control constructs syntactically; return, "
         "U+FFFF glyph and static-op placement prohibitions "
         "are different actions", {}),
    35: ("metrics declaration recommended for blank glyphs "
         "(note recommendation); UPEM 2048, name-resolution, "
         "duplicate metrics, top-level selector, zero-width "
         "metrics and geometry prohibitions share only "
         "2048/metrics, different actions", {}),
    36: ("BMP ascending declaration recommended for large "
         "fonts; U+FFFF idRangeOffset reservation is a "
         "different action", {}),
    37: ("post Format 2.0 permitted charset/length "
         "(external-format statement); U+FFFF post-name "
         "reservation shares only post, different action", {}),
    44: ("multiple compose statements in one glyph are "
         "prohibited (ことはできず, TH050); single-compose "
         "compilation duty is complementary, rest share "
         "only compose (ConstExpr, priority, stab, name "
         "resolution), different actions", {"C": [377]}),
    45: ("affine-transform glyphs need pre-expansion to "
         "simple glyphs (必要とする); compose prohibitions "
         "are different actions", {}),
    48: ("select=All completion cannot be guaranteed "
         "(inability statement, not a prohibition); select "
         "unroll/interpolation/accounting duties are "
         "different actions", {}),
    49: ("round23: DSIG whose signature count cannot be "
         "determined to be 0 (<8 bytes / unknown version) "
         "is also TH070 (確定できない is inability, the "
         "substance is a diagnostic duty); the general "
         "unsupported-input TH070 emit duty 513 is the "
         "same mechanism, complementary", {"C": [513]}),
    52: ("target glyph may be specified by gid/name/unicode; "
         "name-table fixed-value prohibitions share only "
         "name, different actions", {}),
    53: ("uninterpretable embedded instructions are TH070, "
         "not silently dropped; unsupported-profile TH070 "
         "emit duty is complementary", {"C": [513]}),
    54: ("compiler7: keep-append retained prep/glyph FDEF "
         "proven ID overlapping the new function range, or "
         "unprovable ID while new functions exist, is "
         "TH073; new-function ID assignment duty is "
         "complementary (it defines the range the retained "
         "ID must not overlap), rest share only FDEF "
         "(Dead exclusion, call depth, stack peak, frame "
         "address, PushConst32 CALL, asm state leak, "
         "FreeType jump limit), different actions",
         {"C": [360]}),
    69: ("BMP ascending declaration recommended (7.2); "
         "U+FFFF idRangeOffset reservation is a different "
         "action", {}),
}

by_amb = collections.defaultdict(list)
for ai, ci, _ss, _st in amb_an["strong"]:
    by_amb[ai].append(ci)
ok = sorted(by_amb) == sorted(AMB_ADJ)
cats = collections.Counter()
for ai, mains in by_amb.items():
    if ai not in AMB_ADJ:
        continue
    _why, exc = AMB_ADJ[ai]
    named = [a for v in exc.values() for a in v]
    if len(named) != len(set(named)) \
            or not set(named) <= set(mains):
        ok = False
    for cat, lst in exc.items():
        cats[cat] += len(lst)
    cats["D"] += len(mains) - len(named)
check("amb strong: every pair adjudicated exactly once "
      "(76 pairs, 19 amb groups)",
      ok and sum(cats.values()) == 76, f"cats={dict(cats)}")
check("amb adjudication categories C/S/D snapshot",
      cats == {"C": 11, "S": 2, "D": 63}, str(cats))

# --- synthetic injection non-vacuity (python mirror) -----------
synth_spec = """## 1.1 Synthetic
再帰は禁止され、違反時は止める。
頂点を引き裂いてはならない。
小数部は許容されない。
この形式は許容するものとする。
宣言を推奨する。
## 7.4 Changelog
禁止され、は数えない。
"""
_sch, _ssec, synth_clauses = ex.extract(synth_spec)
synth_amb, synth_marked, _sm = ex.extract_ambiguous(synth_spec)
check("synthetic: promoted prohibitions counted, changelog "
      "excluded; amb priority prohib>permit/duty",
      [c["modality"] for c in synth_clauses]
      == ["mustNot", "mustNot"]
      and [a["amb_name"] for a in synth_amb]
      == ["ambProhib", "ambPermit", "ambShould"]
      and synth_marked == 0,
      f"clauses={len(synth_clauses)} "
      f"amb={[a['amb_name'] for a in synth_amb]}")

# --- main header disclosure + generator/sync checks ------------
head = main[:56000]  # widened compiler57, compiler80 (header grew; widened compiler84, not-a-proof phrase at 46064; widened compiler86; widened compiler89, not-a-proof phrase at 48879); widened compiler93, not-a-proof phrase at 52761
check("main header: round9 promotion + amb layer + residual "
      "UNADJUDICATED + regenerate at integration, not a proof",
      "Round 9 (K08)" in head
      and "ambClausesS" in head
      and "ambCandidatePairs" in head
      and "UNADJUDICATED residual" in head
      and "must be regenerated" in head
      and "NOT a proof of absence of contradiction" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable, os.path.join(HERE, script),
                        "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; surface-overflow + no-shared-token residual "
      "unadjudicated; absence of contradiction unproven; "
      "no GA/freeze declaration)")
sys.exit(1 if fails else 0)
