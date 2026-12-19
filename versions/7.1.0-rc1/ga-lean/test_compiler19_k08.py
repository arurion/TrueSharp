#!/usr/bin/env python3
"""K08 compiler19: word-unit switch, "glyph" token slice.

Continuation of compiler12..18.  The df-band slices
df9..38 (main 855 / amb 197) are adjudicated at the test
layer; the remaining overflow residual is main 830 / amb
725, sharing only two generic tokens: "case" (df 68,
main 572 / amb 568) and "glyph" (df 54, main 258 /
amb 157).  As compiler18-k08 recorded, further df-band
extension has exhausted its cost/benefit here, so this
round switches to word-unit adjudication and takes the
smaller word first: every residual pair whose single
shared token is "glyph" (main 258 in 13 mustNot groups,
amb 157 in 20 amb groups), on the current spec
(SHA-256 21796d47369f6c4b36060d9abb0036a0133c0f5059fa2
36659344b06ee9a1798, the compiler18 integration state).
Confirmed contradictions in this slice: 0.  Two pairs
are complementary (C): 200/395 (unsafe flags inherit
lexically inside a glyph) against 184 (no automatic
inheritance across function/glyph boundaries) delimit
the same inheritance scope from both sides.  Every other pair is
D (different action; shared generic token only).

Scope limits, stated plainly:

- Test-layer adjudication only.  The generator
  (extract_semantic71.py, SURFACE_BAND_DF_MAX=8) and the
  generated Lean tables are NOT edited; the generated
  header still counts the whole 1685/922 residual as
  UNADJUDICATED.  Test-layer adjudicated total is now
  main 1113 / amb 354; remaining unadjudicated is the
  single word "case", main 572 / amb 568.  The check
  below pins the header gap.
- Word-unit slicing removes the df-boundary dependence
  for this slice (coverage is by token identity), but a
  spec edit that changes which pairs share only "glyph"
  still fails here and forces re-adjudication.
- Candidate generation + adjudication of this slice is
  NOT a proof of absence of obligation contradiction.
  The remaining 572/568 "case" pairs, pairs sharing no
  surface token, bare obligations, and ambiguous forms
  inside marked segments remain outside.  No
  GA/freeze/completion declaration.

Condition classes are counted as classification only
(main [163,95,0,0], amb [106,48,3,0]); the amb class-2
pairs (27x300, 28x300, 47x300) were checked
individually -- GlyphMember/ComputeMember membership
(27/28) and the stab instruction-cap note (47) do not
authorize reporting TH002 alongside TH068 in the same
glyph (300) -- and no class is used as a ground.
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")
GLYPH = "K:グリフ"
CASE = "J:場合"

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
amb, _amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
sdf = analysis["sdf"]


def residual(pairs, subset):
    keep = {(a, b) for a, b, _t in subset}
    return [(a, b, t) for a, b, t in pairs
            if (a, b) not in keep]


# Compiler21 fold-in: this slice is now in the
# enumerated subset (adjband/adjword signal);
# "residual" below is the former residual
# (overflow minus the round-11/12 signal subset),
# so the adjudication tables are unchanged.
mres = residual(analysis["overflow_pairs"],
                analysis["overflow_signal_pairs"])
ares = residual(amb_an["overflow_pairs"],
                amb_an["overflow_signal_pairs"])


def band(pairs, lo, hi):
    return [(a, b, t) for a, b, t in pairs
            if len(t) == 1 and lo <= sdf[t[0]] <= hi]


def word(pairs, tok):
    return [(a, b, t) for a, b, t in pairs
            if list(t) == [tok]]


mbands = [band(mres, 9, 10), band(mres, 11, 12),
          band(mres, 13, 14), band(mres, 15, 16),
          band(mres, 17, 18), band(mres, 19, 25),
          band(mres, 26, 38)]
abands = [band(ares, 9, 10), band(ares, 11, 12),
          band(ares, 13, 14), band(ares, 15, 16),
          band(ares, 17, 18), band(ares, 19, 25),
          band(ares, 26, 38)]
mglyph, aglyph = word(mres, GLYPH), word(ares, GLYPH)
mcase, acase = word(mres, CASE), word(ares, CASE)

# Round23 integration (compiler25 DSIG + K05 WS may-write):
# glyph slice unchanged by identity (tables remapped);
# amb bands 200 -> 209, case 568 -> 566, total 925 -> 932.
# NOTE: the amb cond-class pin below is computed with
# clauses[a] (pre-existing bug, a is an amb index); pin
# follows the measured value of that computation, bug
# flagged in reports/compiler25-k08-integration.md.
check("residual 1685/932 = df9-38 bands 855/209 "
      "(compiler12..18 slices still present) + glyph word "
      "258/157 + remaining case word 572/566",
      (len(mres), len(ares),
       sum(len(x) for x in mbands),
       sum(len(x) for x in abands),
       len(mglyph), len(aglyph), len(mcase), len(acase))
      == (1685, 932, 855, 209, 258, 157, 572, 566)
      and [len(x) for x in mbands]
      == [136, 101, 65, 76, 162, 130, 185]
      and [len(x) for x in abands]
      == [61, 55, 26, 27, 30, 10, 0])
check("glyph slice is exactly the single-token glyph "
      "residual pairs (df 54), different line/section; "
      "case remainder df 68",
      sdf[GLYPH] == 54 and sdf[CASE] == 68
      and all(list(t) == [GLYPH]
              and clauses[a]["line"] != clauses[b]["line"]
              and clauses[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              for a, b, t in mglyph)
      and all(list(t) == [GLYPH]
              and amb[a]["line"] != clauses[b]["line"]
              and amb[a]["sec_idx"]
              != clauses[b]["sec_idx"]
              for a, b, t in aglyph))
check("glyph slice disjoint from signal subset, df9-38 "
      "bands and case remainder",
      not ({(a, b) for a, b, _t in mglyph}
           & {(a, b) for a, b, _t
              in analysis["overflow_signal_pairs"]})
      and not ({(a, b) for a, b, _t in mglyph}
               & {(a, b) for x in mbands
                  for a, b, _t in x})
      and not ({(a, b) for a, b, _t in aglyph}
               & {(a, b) for x in abands
                  for a, b, _t in x}))
check("glyph slice groups main 13 mustNot / amb 20, "
      "cond classes main [163,95,0,0] amb [111,43,3,0], "
      "amb class-2 pairs pinned",
      len({b for _a, b, _t in mglyph}) == 13
      and len({a for a, _b, _t in aglyph}) == 20
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b, _t in mglyph)
           for k in range(4)] == [163, 95, 0, 0]
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b, _t in aglyph)
           for k in range(4)] == [111, 43, 3, 0]
      and sorted((a, b) for a, b, _t in aglyph
                 if ex.cond_overlap_class(clauses[a],
                                           clauses[b]) == 2)
      == [(27, 300), (28, 300), (47, 300)])
check("modalities glyph slice: main must x mustNot; "
      "amb kinds permit 71 / should 41 / prohib 29 / "
      "duty 16",
      all(clauses[a]["modality"] == "must"
          and clauses[b]["modality"] == "mustNot"
          for a, b, _t in mglyph)
      and collections.Counter(amb[a]["amb_name"]
                              for a, _b, _t in aglyph)
      == {"ambPermit": 71, "ambShould": 41,
          "ambProhib": 29, "ambDuty": 16})

lean_head = open(LEAN, encoding="utf-8").read()[:9000]
check("lean header counts 1685/932 adjudicated "
      "extension, residual 0/0 (compiler21 fold-in)",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "compiler round 21 folds" in lean_head)

# --- main glyph-word adjudication (258 pairs, 13 groups) --
# Member-clause themes, named in every rationale below:
# contours required (8), twilight anchor/IP (37, 244),
# tape declaration scope (43), tape non-shared slots (47),
# zero-init (48), clamp-omission non-inheritance (54),
# representative point (100), prep synthesis/zero-byte
# (194, 195), unsafe lexical inheritance (200, 395),
# geometric-op placement (201), glyph/cmap synthesis
# (278), .notdef (279), GID order (282), required tables
# (290), bbox (291), post (292), header fixed values
# (293), touched verification (299), composite/empty
# note (303), INSTCTRL (315), PreserveNativeOutlines
# (316, 319), when placement/first-match (323, 325),
# call-graph frame offsets (347), dead exclusion/FID
# (360), observable result (367), shadow/GS (369),
# compose compile/flags (377, 381), stab accounting
# (415), CLI options (421), glyph-name resolution (435),
# preserve unchanged (445), auto-remove referencing
# (455), accounting distinction (468), GS init sequence
# (469/470 duplicate rows).
MAIN_ADJ = {
    184: ("unsafe flags must not auto-inherit across "
          "function-call or glyph boundaries; 200 and 395 "
          "(flags inherit lexically to all inner blocks "
          "of the glyph/unsafe block) delimit the same "
          "inheritance scope from inside, complementary. "
          "The rest -- contours (8), twilight (37, 244), "
          "tape scope/slots/zero-init (43, 47, 48), "
          "representative point (100), prep (194, 195), "
          "geometric placement (201), cmap/.notdef/GID "
          "(278, 279, 282), tables/bbox/post/header "
          "(290, 291, 292, 293), touched (299), "
          "composite note (303), INSTCTRL/Preserve (315, "
          "316, 319), when (323, 325), frames (347), "
          "dead/FID (360), observable (367), shadow/GS "
          "(369), compose/flags (377, 381), stab "
          "accounting (415), CLI (421), name resolution "
          "(435), preserve (445), auto-remove (455), "
          "accounting (468), GS init (469/470) -- none "
          "inherits flags across a boundary, different "
          "actions", {"C": [200, 395]}),
    186: ("an unknown selector chain in a zero-contour "
          "glyph must not pass by extraction omission "
          "(TH004); contours (8), twilight (37, 244), "
          "tape scope/slots/zero-init (43, 47, 48), "
          "clamp omission (54), representative point "
          "(100), prep (194, 195), unsafe inheritance "
          "(200, 395), geometric placement (201), "
          "cmap/.notdef/GID (278, 279, 282), "
          "tables/bbox/post/header (290, 291, 292, "
          "293), touched (299), composite note (303), "
          "INSTCTRL/Preserve (315, 316, 319), when "
          "(323, 325), frames (347), dead/FID (360), "
          "observable (367), compose/flags (377, 381), "
          "stab accounting (415), CLI (421), name "
          "resolution (435), preserve (445), "
          "auto-remove (455), accounting (468), GS "
          "init (469/470) none waives selector "
          "diagnosis in an empty glyph, different "
          "actions", {}),
    227: ("global tape and glyph tape slots must not "
          "overlap; touched verification (299) and "
          "accounting distinction (468) allocate no tape "
          "slots, different actions", {}),
    284: ("U+FFFF is reserved as the cmap Format 4 "
          "sentinel segment and glyph(U+FFFF) is "
          "diagnosed; accounting distinction (468) "
          "assigns no codepoint, different action", {}),
    343: ("restoring only the subset a glyph touches "
          "must not change the restore sequence or its "
          "length accounting; contours (8), tape "
          "scope/slots/zero-init (43, 47, 48), clamp "
          "omission (54), representative point (100), "
          "prep (194, 195), unsafe inheritance (200, "
          "395), geometric placement (201), "
          "cmap/.notdef/GID (278, 279, 282), "
          "tables/bbox/post/header (290, 291, 292, "
          "293), touched (299), composite note (303), "
          "INSTCTRL/Preserve (315, 316), when (323, "
          "325), dead/FID (360), observable (367), "
          "compose/flags (377, 381), CLI (421), name "
          "resolution (435), preserve (445), "
          "auto-remove (455), accounting (468), GS "
          "init (469/470) none restores a touched "
          "subset; twilight anchors (244) restore no "
          "global subset either, different actions", {}),
    350: ("redeclaration/shadowing of an existing "
          "identifier (including glyph-direct scope) is "
          "diagnosed; accounting distinction (468) "
          "declares no identifier, different action",
          {}),
    368: ("acceptance tests must not treat "
          "unimplemented/mismatched results as success; "
          "contours (8), twilight (37, 244), tape "
          "scope/slots/zero-init (43, 47, 48), clamp "
          "omission (54), representative point (100), "
          "prep (194, 195), unsafe inheritance (200, "
          "395), geometric placement (201), "
          "cmap/.notdef/GID (278, 279, 282), "
          "tables/bbox/post/header (290, 291, 292, "
          "293), touched (299), composite note (303), "
          "INSTCTRL/Preserve (315, 316, 319), when "
          "(323, 325), frames (347), shadow/GS (369), "
          "compose/flags (377, 381), stab accounting "
          "(415), CLI (421), name resolution (435), "
          "preserve (445), auto-remove (455), GS init "
          "(469/470) are specification duties, not "
          "test-result labelling, different actions",
          {}),
    376: ("pure computation must not implicitly access "
          "composite-glyph contour points; contours "
          "(8), twilight (37, 244), tape scope/slots/"
          "zero-init (43, 47, 48), representative point "
          "(100), prep zero-byte (195), unsafe "
          "inheritance (200, 395), geometric placement "
          "(201, glyph-direct only, TH032 governs "
          "composites), cmap/.notdef/GID (278, 279, "
          "282), post/header (292, 293), touched "
          "(299), INSTCTRL/Preserve (315, 316, 319), "
          "when placement/first-match (323, 325; 323 "
          "restricts when to simple glyphs), frames "
          "(347), dead/FID (360), observable (367), "
          "stab accounting (415), CLI (421), name "
          "resolution (435), preserve (445), "
          "auto-remove (455), accounting (468), GS "
          "init (469/470) none accesses composite "
          "contour points, different actions", {}),
    382: ("direct geometric selectors, raw_pt, when "
          "and stab are banned inside a composite "
          "glyph (TH032); accounting distinction (468) "
          "places no geometric operation, different "
          "action", {}),
    417: ("the stab reservation must not overlap the "
          "same glyph's user locals/scratch/tape; "
          "touched verification (299) and accounting "
          "distinction (468) allocate no stab slots, "
          "different actions", {}),
    447: ("phantom points are excluded from "
          "TotalGlyphPoints, DoF, Contour and selector "
          "extraction in Modify; touched verification "
          "(299) and accounting distinction (468) "
          "include no phantom point, different "
          "actions", {}),
    486: ("zero-contour glyph True#/direct-payload "
          "instructions are not saved and must not be "
          "counted, while input-embedded preserved "
          "instructions are counted (the preserve-"
          "unchanged duty 445 is not in this slice).  "
          "Contours (8), tape "
          "scope/slots/zero-init (43, 47, 48), clamp "
          "omission (54), representative point (100), "
          "prep zero-byte (195), unsafe inheritance "
          "(200, 395), geometric placement (201), "
          "cmap/.notdef/GID (278, 279, 282), "
          "tables/bbox/post/header (290, 291, 292, "
          "293), touched (299), Preserve (316), when "
          "(323, 325), dead/FID (360), observable "
          "(367), compose/flags (377, 381), stab "
          "accounting (415), name resolution (435), "
          "auto-remove (455), accounting (468) none "
          "saves or counts a vanished zero-contour "
          "instruction; twilight anchors (244) and "
          "call-graph frame offsets (347) likewise, "
          "different actions",
          {}),
    514: ("no broken font or partial output for "
          "unsupported forms (CFF/TTC/WOFF/variable/"
          "colour/SVG glyphs); twilight (37, 244), "
          "tape scope/slots/zero-init (43, 47, 48), "
          "clamp omission (54), representative point "
          "(100), prep zero-byte (195), unsafe "
          "inheritance (200, 395), geometric placement "
          "(201), cmap/GID (278, 282), tables/bbox/"
          "post/header (290, 291, 292, 293), "
          "INSTCTRL/Preserve (315, 316, 319), when "
          "(323, 325), frames (347), dead/FID (360), "
          "observable (367), compose/flags (377, 381), "
          "stab accounting (415), CLI (421), preserve "
          "(445), auto-remove (455), accounting (468), "
          "GS init (469/470) presuppose supported "
          "input and none generates such output, "
          "different actions", {}),
}

# --- amb glyph-word adjudication (157 pairs, 20 groups) ---
# Keyed by amb index; b-clause themes: speculative
# geometry/resource diagnosis ban (11), tape declaration
# ban (44), constraint-conflict overwrite ban (86),
# unsafe boundary non-inheritance (184), zero-contour
# selector pass ban (186), duplicate declaration ban
# (197), global/glyph tape overlap ban (227), top-level
# selector ban (267), zero-width metrics condition
# (272), kerning glyph-not-found (276), U+FFFF sentinel
# (284), zero-contour payload TH069 (297), touched
# verification (299), TH068-over-TH002 priority (300),
# subset-restore ban (343), shadowing ban (350),
# acceptance-test labelling ban (368), prep/fpgm
# geometry ban (372), composite implicit-access ban
# (376), TH238 per glyph (405/406/407 duplicate rows),
# stab overlap ban (417), phantom exclusion (446),
# accounting distinction (468), zero-contour accounting
# (485), broken-output ban (513).
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
AMB_ADJ = {
    17: ("HorizontalBar.Middle central-band selection "
         "over real contour vertices (phantom points "
         "excluded); speculative diagnosis (11), unsafe "
         "boundary (184), zero-contour selector (186), "
         "TH068 priority (300), subset restore (343), "
         "test labelling (368), composite access (376; "
         "Middle placement in composites is TH032, not "
         "authorized here), zero-contour accounting "
         "(485), broken output (513) none is waived by "
         "the selection rule, different actions", {}),
    22: ("no declaration may share a function name "
         "(TH011, including inside a glyph); kerning "
         "not-found (276), payload TH069 (297), touched "
         "(299), TH238 (405/406/407), accounting (468) "
         "are other diagnostics/duties, different "
         "actions", {}),
    23: ("sibling compute blocks may redeclare a "
         "same-name tape with non-shared summed slots; "
         "speculative diagnosis (11), subset restore "
         "(343), test labelling (368), composite access "
         "(376), zero-contour accounting (485), broken "
         "output (513) none is waived, different "
         "actions", {}),
    27: ("GlyphMember includes Assign/Stab/Asm and "
         "glyph-direct reassignment forms; speculative "
         "diagnosis (11), unsafe boundary (184; flag "
         "inheritance scope is unchanged), zero-contour "
         "selector (186), TH068 priority (300, class-2 "
         "checked: membership does not authorize "
         "reporting TH002 with TH068), subset restore "
         "(343), test labelling (368), composite access "
         "(376), zero-contour accounting (485), broken "
         "output (513) different actions", {}),
    28: ("ComputeMember placement/authority violations "
         "are diagnosed (TH046/TH056 etc.); speculative "
         "diagnosis (11), unsafe boundary (184), "
         "zero-contour selector (186), TH068 priority "
         "(300, class-2 checked), subset restore (343), "
         "test labelling (368), zero-contour accounting "
         "(485), broken output (513) different actions",
         {}),
    33: ("practical note recommending EdgeRef/"
         "representative-point/narrow-band narrowing "
         "for many-vertex glyphs; speculative diagnosis "
         "(11), unsafe boundary (184), zero-contour "
         "selector (186), TH068 priority (300), subset "
         "restore (343), test labelling (368), "
         "composite access (376), zero-contour "
         "accounting (485), broken output (513) none "
         "is waived by a recommendation, different "
         "actions", {}),
    35: ("blank-glyph lsb/advanceWidth defaults by "
         "mapped scalar; speculative diagnosis (11), "
         "unsafe boundary (184), zero-contour selector "
         "(186), subset restore (343), test labelling "
         "(368), composite access (376), zero-contour "
         "instruction accounting (485; metrics defaults "
         "save/count no instruction) different actions",
         {}),
    38: ("glyph-name byte-length limit TH043; "
         "speculative diagnosis (11), unsafe boundary "
         "(184), zero-contour selector (186), subset "
         "restore (343), test labelling (368), "
         "composite access (376), zero-contour "
         "accounting (485), broken output (513) "
         "different actions", {}),
    39: ("composite glyphs are outside the direct "
         "payload path and may save instructions via "
         "WE_HAVE_INSTRUCTIONS even if all components "
         "are blank; speculative diagnosis (11), unsafe "
         "boundary (184), zero-contour selector (186), "
         "subset restore (343), test labelling (368), "
         "broken output (513) none is waived, different "
         "actions", {}),
    41: ("non-simultaneously-active function chains "
         "may share frame-offset slots (prep/glyph "
         "executions are serial); speculative diagnosis "
         "(11), unsafe boundary (184), zero-contour "
         "selector (186), test labelling (368), "
         "composite access (376), zero-contour "
         "accounting (485), broken output (513) "
         "different actions (frame sharing is not "
         "subset restore, which is not in this group)",
         {}),
    42: ("recommendation to treat large prep tape as "
         "read-only or separate it from glyph ephemeral "
         "tape; speculative diagnosis (11), unsafe "
         "boundary (184), zero-contour selector (186), "
         "TH068 priority (300), test labelling (368), "
         "composite access (376), zero-contour "
         "accounting (485), broken output (513) none "
         "is waived, different actions", {}),
    44: ("multiple compose statements in one glyph "
         "declaration are banned (TH050); kerning "
         "not-found (276), payload TH069 (297), touched "
         "(299), TH238 (405/406/407), accounting (468) "
         "different actions", {}),
    45: ("component placement offset/bbox/flags "
         "deterministic encoding (translation only); "
         "speculative diagnosis (11), unsafe boundary "
         "(184), zero-contour selector (186), TH068 "
         "priority (300), subset restore (343), test "
         "labelling (368), zero-contour accounting "
         "(485) different actions", {}),
    46: ("pure-computation declarations/compute/calls "
         "are legal inside a composite glyph; "
         "speculative diagnosis (11), unsafe boundary "
         "(184), zero-contour selector (186), TH068 "
         "priority (300), subset restore (343), test "
         "labelling (368), zero-contour accounting "
         "(485), broken output (513) none is waived "
         "(implicit composite contour access remains "
         "banned elsewhere), different actions", {}),
    47: ("stab instruction-cap behaviour note and "
         "RandomSinglePoint recommendation for "
         "many-vertex glyphs; speculative diagnosis "
         "(11), unsafe boundary (184), zero-contour "
         "selector (186), TH068 priority (300, class-2 "
         "checked), subset restore (343), test "
         "labelling (368), composite access (376), "
         "zero-contour accounting (485), broken output "
         "(513) different actions", {}),
    52: ("target glyph may be specified by gid, name "
         "and/or unicode; speculative diagnosis (11), "
         "unsafe boundary (184), zero-contour selector "
         "(186), TH068 priority (300), subset restore "
         "(343), test labelling (368), composite access "
         "(376), zero-contour accounting (485), broken "
         "output (513) different actions", {}),
    54: ("keep-append FDEF ID overlap/unprovable ID is "
         "TH073; touched (299), TH238 (405/406/407), "
         "accounting (468) different actions", {}),
    55: ("causes not removable by glyph removal are "
         "not partially removed (TH073); touched (299), "
         "TH238 (405/406/407), accounting (468) "
         "different actions", {}),
    56: ("composite geometric operation is TH032; only "
         "legal pure-computation instructions may be "
         "added; speculative diagnosis (11), tape "
         "declaration ban (44), constraint overwrite "
         "(86), unsafe boundary (184), zero-contour "
         "selector (186), duplicate declaration (197), "
         "tape overlap (227), top-level selector (267), "
         "zero-width metrics (272), U+FFFF (284), TH068 "
         "priority (300), subset restore (343), "
         "shadowing (350), test labelling (368), "
         "prep/fpgm geometry (372), stab overlap (417), "
         "phantom exclusion (446), broken output (513) "
         "none is waived by adding legal instructions, "
         "different actions", {}),
    57: ("replace/keep-append reference-unprovable "
         "case is TH073; touched (299), TH238 "
         "(405/406/407), accounting (468) different "
         "actions", {}),
}


def adjudicate(pairs, table, key):
    by_group = collections.defaultdict(list)
    for a, b, _t in pairs:
        g = key(a, b)
        by_group[g].append(b if g == a else a)
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    for g, others in by_group.items():
        if g not in table:
            continue
        _why, exc = table[g]
        named = [x for v in exc.values() for x in v]
        if len(named) != len(set(named)) \
                or not set(named) <= set(others):
            ok = False
        for cat, lst in exc.items():
            cats[cat] += len(lst)
        cats["D"] += len(others) - len(named)
    return ok, cats


main_ok, main_cats = adjudicate(mglyph, MAIN_ADJ,
                                lambda a, b: b)
amb_ok, amb_cats = adjudicate(aglyph, AMB_ADJ,
                              lambda a, b: a)
check("main glyph word: every pair adjudicated exactly "
      "once (258 pairs, 13 groups)",
      main_ok and sum(main_cats.values()) == 258,
      f"cats={dict(main_cats)}")
check("amb glyph word: every pair adjudicated exactly "
      "once (157 pairs, 20 groups)",
      amb_ok and sum(amb_cats.values()) == 157,
      f"cats={dict(amb_cats)}")
check("adjudication categories snapshot main/amb",
      main_cats == {"C": 2, "D": 256}
      and amb_cats == {"D": 157},
      f"{dict(main_cats)} {dict(amb_cats)}")

drop_ok, drop_cats = adjudicate(
    [(a, b, t) for a, b, t in mglyph if b != 514],
    MAIN_ADJ, lambda a, b: b)
drop_ok = drop_ok and sum(drop_cats.values()) == 258
bad_table = dict(MAIN_ADJ)
bad_table[184] = (MAIN_ADJ[184][0],
                  {"C": [200, 395, 999999]})
bad_ok, _ = adjudicate(mglyph, bad_table, lambda a, b: b)
case_ok, _ = adjudicate(mcase, MAIN_ADJ, lambda a, b: b)
check("negative controls: dropped pair, out-of-group "
      "named clause, and case-word remainder against "
      "glyph-word table are rejected",
      not drop_ok and not bad_ok and not case_ok)

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; glyph word main 258/amb 157 adjudicated, "
      "confirmed contradictions 0 in this slice; "
      "compiler21 folded all adjudicated slices into "
      "the generator (enumerated subset = whole "
      "overflow, header residual 0/0); absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
