#!/usr/bin/env python3
"""K08 round 4/6/7/9/10/11: semantic clause segmentation + candidates.

Extends the round-3 occurrence inventory (extract_normative71.py:
405 MUST/MUST NOT/MAY token occurrences) with a *semantic layer*:

- Segmentation: normative-body lines (before the 7.4 changelog
  heading, fenced code excluded) are split into sentence segments
  on `。` and table-cell `|`.  One clause row is emitted per
  deontic marker in a segment.
- Marker lexicon (explicit, stated convention): English
  MUST / MUST NOT / MAY / SHOULD / SHOULD NOT and Japanese
  なければならない・なければならず (duty), てはならない・
  てはならず (prohibition, general form including
  してはならない; round 9 widening, see below)・
  禁止される/する/だ/である/され、 (prohibition; the
  continuative 禁止され、 was added in round 9), してよい・
  してもよい (permission), 必須である/とし/とする/だ (duty).
  A Japanese marker immediately followed by a parenthetical
  English marker of the same modality is ONE bilingual clause,
  not two.  Ambiguous forms (できる, 許容される, 認める,
  plain する/とする duties without a marker) are NOT counted
  as main clauses; coverage is therefore a stated lower
  bound, not semantic completeness.  Round 9 inventories the
  ambiguous forms in a separate layer instead (see below).
- Per-clause fields: section index (same numbering as
  NormativeLaw71), line, modality, marker kind (en/ja/both),
  mention flag (1.2 keyword definitions), historical flag
  (rc64-era statement with だった), explicit-condition flag
  (場合/とき/ならば/限り/においては in segment), explicit
  actor code (コンパイラは/実装は/... in segment; 0 = implicit,
  which is the majority), diagnostic codes split by role
  (thEmit: code followed within 30 chars by を送出/とする/
  を報告/として止め/へ化け/に化け/として処理/で止める;
  thMention: any other co-occurring code), and a verbatim
  excerpt (substring of the cited spec line, capped at 200
  chars).

Contradiction check redesign: the rc63 table compared only
clauses sharing (subject, condKey); duplicate groups were 0
(condKey was the line number in 177/204 rows), so the check
was vacuous.  Here candidate generation is non-vacuous by
construction: a diagnostic code is a *candidate* iff some
non-mention, non-historical duty clause has it in thEmit and
some non-mention, non-historical prohibition clause also has
it in thEmit.  Candidates are NOT contradictions: condition
scopes, priority/suppression rules, anti-substitution rules
and segment-level action-scope errors all produce candidates
that a human must adjudicate (see reports/round4-k08.md).
A synthetic-pair theorem in the generated Lean shows the
predicate actually fires on a planted must/mustNot pair
(non-vacuity), which the old check never demonstrated.

Round 6 mechanizable extension (reports/round6-k08.md):
- Subject classification: a stated keyword lexicon (SUBJECTS,
  priority order) over the full segment gives subjectMask
  (all hits) and primarySubject (first priority hit, 0 =
  unclassified).  This is surface classification, not a
  semantic subject proof; multi-hit and unclassified counts
  are reported in the generated header.
- Condition overlap: the condition span (text up to the
  first explicit condition marker 場合/とき/ならば/限り/
  においては; empty if none) is classified by a stated facet
  lexicon (COND_FACETS) into condMask, and numeric literals
  in the span into condNums.  Facet disjointness is NOT used
  to prune candidates (disjoint facets do not prove disjoint
  conditions); pairs are only classified by overlap class
  for adjudication.  Conditions without an explicit marker
  are missed (stated limit).
- Code-less obligation candidates: must/mustNot clause pairs
  with no diagnostic code at all (thEmit and thMention both
  empty, mentions/historical excluded) sharing a *specific*
  backtick object token (normalized identifier/number token
  whose document frequency among code-less must/mustNot
  clauses is 2..5).  Pairs sharing only generic tokens
  (df > 5, e.g. tape/prep) were counted in the header as an
  unadjudicated residual in round 6, not silently dropped.
  Subject and condition masks classify candidates; they do
  not prune them, so lexicon misses cannot hide a
  specific-token pair.

Round 7 extension (reports/round7-k08.md):
- Generic-token pairs are now enumerated explicitly
  (genericCandidatePairs: code-less must/mustNot sharing a
  generic backtick token, df > 5, and no specific token),
  mechanically classified by mustNot group, shared token,
  condition-overlap class, section and subject overlap for
  adjudication.  Classification sorts/groups pairs; it does
  not prune them and a class is not a verdict.
- Token-less clauses (no backtick object token at all;
  objTokenCount = 0) get a surface-token candidate channel:
  outside backtick spans, ASCII identifiers (len >= 3),
  numbers (hex or >= 2 digits), katakana runs (len >= 3)
  and kanji runs (len >= 2) are surface tokens (kind-prefixed
  A:/N:/K:/J:); a code-less must/mustNot pair with at least
  one token-less side, no shared backtick token, and a
  shared surface token of df 2..5 among code-less clauses
  is a surface candidate.  Pairs sharing no such surface
  token, pairs where both sides carry (unshared) backtick
  tokens, marker-less duties and ambiguous forms remain
  outside candidate generation (stated residual).

Round 9 extension (reports/round9-k08.md):
- Lexicon promotion of unambiguous missed prohibition
  forms: してはならない/してはならず widened to the general
  てはならない/てはならず (any verb, not only する), and
  the continuative 禁止され、 added beside 禁止される.
  These are inflections/general forms of existing markers,
  not new vocabulary; segments previously uncounted (or, in
  one case, counted only as a MUST duty because the segment
  also carried (MUST)) become mustNot clauses and enter all
  existing candidate channels.  Clause indices after the
  first insertion shift; the round-6/7 adjudication tables
  were remapped by clause identity and re-verified.
- Ambiguous-form layer: segments with NO main marker (and
  outside the 1.2 definitions) carrying an ambiguous
  deontic form are inventoried as ambClausesS, one row per
  segment, kind by stated priority lexicon: ambProhib
  (できない/できず/許容されない/許されない/認められない/
  認めず), ambPermit (できる/でき、/許容する・され・し/
  許され/認める/認められる), ambDuty (ものとする/
  必要である・だ・とする・とし/義務である・とする),
  ambShould (推奨される・する・され/望ましい).  These
  forms are genuinely ambiguous (inability vs prohibition,
  ability/definition vs permission, recommendation in a
  note vs should), so they are NOT merged into
  must/mustNot/may/should counts.  Candidate generation
  extends to them only on the strong channels: an
  ambProhib segment against a main must clause, and an
  ambPermit/ambDuty/ambShould segment against a main
  mustNot clause (mentions/historical excluded), sharing a
  specific backtick token (same df 2..5 dictionary) or a
  thEmit diagnostic code (ambCandidatePairs).  Pairs
  sharing only a generic or surface token are counted in
  the generated header as an unadjudicated residual;
  pairs sharing nothing, plain する/とする marker-less
  duties, and ambiguous forms inside already-marked
  segments remain outside candidate generation.

Round 10 extension (reports/round10-k08.md):
- The round-9 weak ambiguous channels are enumerated, not
  only counted: ambWeakGenericCandidatePairs (sharing only
  a generic backtick token) and ambWeakSurfaceCandidatePairs
  (token-less side, sharing only a df 2..5 surface token),
  mechanically classified and adjudicated in
  ga-lean/test_k08_round10_k08.py.
- df-boundary countermeasure, backtick side: a third
  dictionary, rareTokenNames, holds every remaining backtick
  object token (eligible-universe df 0..1, including tokens
  that occur only in coded clauses or ambiguous segments).
  Specific (df 2..5) / generic (df > 5) / rare (df 0..1)
  partition ALL backtick object tokens, so an ambiguous
  pair sharing a backtick token (or a thEmit code) stays in
  the union of the strong / weak-generic / rare channels
  whatever the df does; df changes only move it between
  channels, and adjudication is keyed on the union.
  ambRareCandidatePairs enumerates the rare channel.
  The main code-less backtick channels already had this
  property (sharing implies df >= 2, specific/generic
  partition df >= 2).
- df-boundary countermeasure, surface side: no such
  partition is feasible (generic surface vocabulary such as
  場合/グリフ makes the df > 5 overflow channel explode:
  counted in the header, not enumerated).  Instead the
  overflow destination is counted (main and ambiguous
  pairs sharing only a df > 5 surface token), and
  boundary-dependent pairs (every shared token at the df
  boundary: specific/surface df 2 or 5, generic df 6) are
  mechanically classified and counted per channel, so a
  regeneration that drops a pair from every channel fails
  the adjudication-union tests and forces an explicit,
  recorded removal instead of a silent disappearance.
  Surface pairs can still leave candidate generation when
  their shared token crosses df 5 -> 6; that is a stated
  residual, not a solved problem.

Round 11 extension (reports/round11-k08.md):
- The round-10 surface-overflow pairs (main 2283,
  ambiguous 1018: sharing only a df > 5 surface token) are
  mechanically classified as a whole (minimum shared-token
  df band, shared-token count, condition class, section /
  line, subject overlap, token-less side, dominant token).
  Classification groups pairs; it prunes nothing.
- An adjudicatable signal subset is enumerated in Lean
  (surfaceOverflowSubsetCandidatePairs /
  ambSurfaceOverflowSubsetCandidatePairs): overflow pairs
  with at least one of (band) a shared token of df 6..8,
  the specificity tier immediately beyond the df 2..5
  surface channel, (multi) at least two shared overflow
  tokens, or (line) both clauses on the same spec line.
  Main 479 / ambiguous 146 pairs, all adjudicated in
  ga-lean/test_k08_round11_k08.py.  The remaining overflow
  pairs (main 1804 / ambiguous 872; by construction a
  single shared token of df >= 9 and different lines) stay
  an UNADJUDICATED residual, counted in the header.  The
  subset boundary is still df-dependent: a band-only pair
  whose token crosses df 8 -> 9 leaves the subset for the
  residual (and df 6 -> 5 enters the df 2..5 surface
  channel); adjudication coverage is asserted on the
  enumerated subset, so a regeneration that drops an
  adjudicated pair fails and forces an explicit recorded
  removal.  No partition makes the surface side
  df-independent; that remains a stated residual.

Round 12 extension (reports/round12-k04k08.md):
- The signal subset gains a fourth signal, (section) both
  clauses in the same spec section (secIdx present and
  equal; section-less pairs do not fire on section alone).
  This is the round-11 residual's same-section part
  (main 137 / ambiguous 56 pairs, single shared token of
  df >= 9, different lines), adjudicated in
  ga-lean/test_k08_round12_k08.py.  The subset becomes
  main 616 / ambiguous 202; the remaining overflow pairs
  (main 1667 / ambiguous 816; single shared token of
  df >= 9, different lines AND different sections) stay
  an UNADJUDICATED residual.  Same-section is a proximity
  signal like same-line, not a verdict; the df dependence
  of the band tier is unchanged, and a section-only pair
  whose shared token crosses df 5 -> 6 still enters the
  overflow from the df 2..5 surface channel (and df 6 -> 5
  leaves it), so the surface side is still not
  df-independent.

Compiler round 7 re-adjudication (reports/compiler7-k08.md):
- Spec edits since round 12 (extensions .tsharp/.trs,
  replace static proof, FDEF range, auto-remove opt-in)
  added may/must clauses and two ambProhib fragments
  (keep-append retained-FDEF-ID overlap TH073; partial-
  removal ban).  Every new candidate pair in the
  enumerated channels was adjudicated in the round-7/9/
  10/11/12 tests (confirmed contradictions 0); new
  single-token df >= 9 different-line/different-section
  overflow pairs joined the UNADJUDICATED residual.
  Adjudication tables were remapped by clause identity
  for the index shifts; no pair was silently dropped.

Compiler rounds 12-20 adjudication, folded into the
generator in compiler round 21 (reports/compiler21-k08.md):
- The round-11/12 residual (single shared surface token of
  df >= 9, different lines and sections; main 1685 /
  ambiguous 922 on the current spec) was adjudicated at
  the test layer in slices that partition it exactly:
  df 9..38 bands (compiler12-18, main 855 / ambiguous
  197), the glyph word K:グリフ (compiler19, 258/157)
  and the case word J:場合 (compiler20, 572/568),
  confirmed contradictions 0 in those slices.  Until
  compiler21 the generated header still counted the whole
  1685/922 as UNADJUDICATED.
- The signal subset now also fires on (adjband) a shared
  overflow token of df 9..38 and (adjword) a shared
  overflow token that is K:グリフ or J:場合, i.e. exactly
  the adjudicated slices, mechanically defined.  The
  round-11/12 signals (band df 6..8 / multi / line /
  section) are unchanged and remain available as
  overflow_signal; the subset predicate uses
  overflow_subset_signal (old signals + adjudicated
  extension).  On the current spec the subset is the
  whole overflow (main 2301 / ambiguous 1148) and the
  residual is 0/0.  The residual definition is NOT
  removed: a future pair whose single shared token has
  df >= 39 and is neither adjudicated word (or a df 9..38
  token crossing to df 39) re-enters the UNADJUDICATED
  residual, counted in the header, and forces recorded
  re-adjudication instead of being silently absorbed.
  The word slices have no df boundary, matching the
  compiler19/20 adjudication; the adjband slice keeps
  its df 38 -> 39 boundary dependence, matching
  compiler12-18.  Candidate generation itself is
  unchanged: no pair enters or leaves the overflow, pairs
  only move from the counted residual into the enumerated
  subset.

Compiler round 22 extension outside candidate generation
(reports/compiler22-k08.md):
- Every opposite-modality pair universe is now partitioned
  and counted (outside_same_line_analysis): main live
  must x mustNot (325 x 179 = 58175) and ambiguous
  non-historical segment x live opposite-modality clause
  (15026).  The partition is, in order, the existing
  enumerated channels, thEmit-sharing pairs, pairs sharing
  a backtick object token but gated out of the channels
  (main 841: a coded side, since both-eligible sharing
  always lands in specific/generic; ambiguous 0, since
  specific/generic/rare partition all backtick tokens),
  pairs sharing a surface token but gated out (main 6763,
  ambiguous 1061: both-sides-backticked or coded side),
  and pairs sharing NOTHING (no surface token, no backtick
  object token, no thEmit code), split by proximity:
  same spec line (main 87, ambiguous 23), same section
  only (main 1726, ambiguous 378), different section
  (main 45832, ambiguous 11772).
- The same-line share-nothing tier is the first slice
  outside candidate generation to be enumerated and
  adjudicated (compiler22 test; confirmed contradictions
  0 in that slice).  Same-line is the proximity signal
  already used inside the overflow, extended to zero
  shared tokens; membership uses no df threshold, so this
  slice is df-independent given clause extraction (a
  share-nothing pair is in no token channel whatever the
  df values do).  Enumeration is Python/test-layer only:
  the Lean SClause/AClause rows carry only df-banded token
  masks, not the full token sets, so the share-nothing
  predicate cannot yet be reproduced in Lean; the
  generated header counts the slice and the remaining
  outside partition instead.  The rest of the outside
  partition (gated shared-token pairs, same-section and
  different-section share-nothing pairs), bare marker-less
  duties, ambiguous forms inside marked segments, and
  may/should pairings remain UNADJUDICATED.

Compiler round 23 extension outside candidate generation
(reports/compiler23-k08.md):
- The next tier is the slice of the gated shared-surface
  category that the surface / weak-surface channels drop
  ONLY on the token-less gate: both sides carry a backtick
  object token, no backtick token and no thEmit code is
  shared, and a df 2..5 surface token is shared (main
  pairs are code-less on both sides, as the main surface
  channel requires; ambiguous pairs follow the
  weak-surface channel, whose clause side may be coded).
  Main 67 / ambiguous 85 pairs, enumerated in Lean as
  gatedSurfaceCandidatePairs /
  ambGatedSurfaceCandidatePairs (the clause rows already
  carry objTokenCount, the df 2..5 surface mask and the
  specific/generic/rare token lists this predicate needs,
  unlike the compiler22 share-nothing slice) and
  adjudicated in the compiler23 test (confirmed
  contradictions 0 in that slice).  The slice is
  df-boundary dependent like the surface channel itself:
  a shared token crossing df 5 -> 6 moves the pair into
  the gated residual (main 6763-67=6696 / ambiguous
  1067-85=982 pairs), which stays UNADJUDICATED, as do
  gated shared-backtick pairs, share-nothing
  same-section / different-section pairs, bare
  marker-less duties, ambiguous forms inside marked
  segments and may/should pairings.  Candidate
  generation itself is unchanged: these pairs are a
  separate enumerated list, not merged into the surface
  channels.

Compiler round 24 extension outside candidate generation
(reports/compiler24-k08.md):
- The gated shared-backtick category itself (main 841,
  ambiguous 0 in the compiler22 partition) is enumerated
  in Lean as gatedObjCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).  A pair is
  in the slice iff it is a live (non-mention,
  non-historical) must x mustNot pair sharing a backtick
  object token, sharing no thEmit code, with at least
  one coded side (thEmit or thMention non-empty).  That
  is exactly the partition category: a both-code-less
  pair sharing a backtick token is in the specific /
  generic channels (the shared token has eligible df
  >= 2), the surface / overflow channels require no
  shared backtick token, and thEmit-sharing pairs are
  the separate th_emit category.  The ambiguous side is
  empty by construction, not by omission: the strong /
  weak-generic / rare channels partition every shared
  backtick token (specific/generic/rare) whatever the
  clause side's coding, so no ambiguous pair is gated
  out on a shared backtick token.  Membership uses no
  df threshold: df movement only moves a shared token
  between the specific/generic/rare dictionaries, and
  the predicate checks all three.  Candidate generation
  itself is unchanged: these pairs are a separate
  enumerated list, not merged into the code-less
  channels.  The remaining outside categories (gated
  shared-surface residual main 6696 / ambiguous 982,
  share-nothing same-section / different-section pairs,
  bare marker-less duties, ambiguous forms inside
  marked segments, may/should pairings) and the
  compiler22 same-line slice's Lean enumeration remain
  UNADJUDICATED / not done.

Compiler round 26 extension outside candidate generation
(reports/compiler26-k08.md):
- The next tier is the df 2..5 tier of the gated
  shared-surface residual: pairs sharing a df 2..5
  surface token, sharing no backtick token and no thEmit
  code, that the surface channels drop on the coded-side
  gate (main 627: live must x mustNot with at least one
  coded side; ambiguous 0).  Together with the surface
  channel (both code-less, token-less side) and the
  compiler23 slice (both code-less, both sides
  backticked) this partitions every main pair sharing a
  df 2..5 surface token with no shared backtick/thEmit
  code by coding and token presence; on the ambiguous
  side the weak-surface channel (token-less side) and
  the compiler23 slice (both sides backticked) already
  partition that tier whatever the clause side's coding,
  so the ambiguous residual of the tier is empty by
  construction, not hard-coded empty.  Enumerated in
  Lean as gatedCodedSurfaceCandidatePairs and
  adjudicated (confirmed contradictions 0 in that
  slice).  Membership is df-boundary dependent like the
  surface channel: a shared token crossing df 5 -> 6
  moves the pair into the remaining gated residual
  (main 6139 / ambiguous 1005, now exactly the pairs
  sharing no df 2..5 dictionary token: all-df>5
  5169/880, mixed df>5 + eligible-df 0..1 249/26,
  all eligible-df 0..1 721/99), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are a separate enumerated
  list, not merged into the surface channel.

Compiler round 27 extension outside candidate generation
(reports/compiler27-k08.md):
- The next tier is the df 6..8 band tier of the gated
  shared-surface residual left by compiler26: pairs
  sharing a df 6..8 surface token (the round-11 band
  dictionary), sharing no df 2..5 surface token, no
  backtick token and no thEmit code, that candidate
  generation drops on its gates (main 552: live must x
  mustNot with at least one coded side or both sides
  backticked -- the both-code-less token-less-side
  remainder is the overflow channel; ambiguous 86:
  both sides backticked -- the token-less-side
  remainder is the ambiguous overflow channel, whatever
  the clause side's coding).  Enumerated in Lean as
  gatedBandSurfaceCandidatePairs /
  ambGatedBandSurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at both band
  edges: a shared token crossing df 5 -> 6 enters the
  band tier from the df 2..5 tier, and crossing
  df 8 -> 9 leaves it for the remaining gated residual
  (main 5587 / ambiguous 919, now exactly the pairs
  sharing no df 2..8 dictionary token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 28 extension outside candidate generation
(reports/compiler28-k08.md):
- The next tier is the df 9..11 band tier of the gated
  shared-surface residual left by compiler27: pairs
  sharing a df 9..11 surface token, sharing no df 2..8
  surface token, no backtick token and no thEmit code,
  that candidate generation drops on its gates (main
  552: live must x mustNot with at least one coded side
  or both sides backticked -- the both-code-less
  token-less-side remainder is the overflow channel;
  ambiguous 91: both sides backticked -- the
  token-less-side remainder is the ambiguous overflow
  channel, whatever the clause side's coding).
  Enumerated in Lean as gatedBand2SurfaceCandidatePairs /
  ambGatedBand2SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at both band
  edges: a shared token crossing df 8 -> 9 enters the
  band tier from the df 6..8 tier, and crossing
  df 11 -> 12 leaves it for the remaining gated residual
  (main 5035 / ambiguous 828, now exactly the pairs
  sharing no df 2..11 dictionary token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 29 extension outside candidate generation
(reports/compiler29-k08.md):
- The next tier is the df 12..16 band tier of the gated
  shared-surface residual left by compiler28: pairs
  sharing a df 12..16 surface token, sharing no df 2..11
  surface token, no backtick token and no thEmit code,
  that candidate generation drops on its gates (main
  505: live must x mustNot with at least one coded side
  or both sides backticked -- the both-code-less
  token-less-side remainder is the overflow channel;
  ambiguous 67: both sides backticked -- the
  token-less-side remainder is the ambiguous overflow
  channel, whatever the clause side's coding).
  Enumerated in Lean as gatedBand3SurfaceCandidatePairs /
  ambGatedBand3SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at both band
  edges: a shared token crossing df 11 -> 12 enters the
  band tier from the df 9..11 tier, and crossing
  df 16 -> 17 leaves it for the remaining gated residual
  (main 4530 / ambiguous 761, now exactly the pairs
  sharing no df 2..16 dictionary token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 30 extension outside candidate generation
(reports/compiler30-k08.md):
- The next tier is the df 17..18 band tier of the gated
  shared-surface residual left by compiler29: pairs
  sharing a df 17..18 surface token, sharing no df 2..16
  surface token, no backtick token and no thEmit code,
  that candidate generation drops on its gates (main
  577: live must x mustNot with at least one coded side
  or both sides backticked -- the both-code-less
  token-less-side remainder is the overflow channel;
  ambiguous 67: both sides backticked -- the
  token-less-side remainder is the ambiguous overflow
  channel, whatever the clause side's coding).
  Enumerated in Lean as gatedBand4SurfaceCandidatePairs /
  ambGatedBand4SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at both band
  edges: a shared token crossing df 16 -> 17 enters the
  band tier from the df 12..16 tier, and crossing
  df 18 -> 19 leaves it for the remaining gated residual
  (main 3953 / ambiguous 694, now exactly the pairs
  sharing no df 2..18 dictionary token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 31 extension outside candidate generation
(reports/compiler31-k08.md):
- The next tier is the df 19..38 band tier of the gated
  shared-surface residual left by compiler30: pairs
  sharing a df 19..38 surface token, sharing no df 2..18
  surface token, no backtick token and no thEmit code,
  that candidate generation drops on its gates (main
  432: live must x mustNot with at least one coded side
  or both sides backticked -- the both-code-less
  token-less-side remainder is the overflow channel;
  ambiguous 17: both sides backticked -- the token-less
  remainder is the ambiguous overflow channel whatever
  the clause side's coding).  Band width measured on the
  compiler30 residual: df 19..20 main 31 / ambiguous 7,
  df 19..25 main 171 / ambiguous 13, df 19..34 main
  263 / ambiguous 17, df 19..36 main 331 / ambiguous
  17, df 19..38 main 432 / ambiguous 17, df 19..54
  main 1170 / ambiguous 320 (the df 54 glyph word and
  df 68 case word are the only dictionary tokens above
  38); df 19..38 is close to the established one-round
  scale and the next token would more than double it.
  Enumerated in Lean as gatedBand5SurfaceCandidatePairs /
  ambGatedBand5SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at both band
  edges: a shared token crossing df 18 -> 19 enters the
  band tier from the df 17..18 tier, and crossing
  df 38 -> 39 leaves it for the remaining gated residual
  (main 3521 / ambiguous 677, now exactly the pairs
  sharing no df 2..38 dictionary token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 32 extension outside candidate generation
(reports/compiler32-k08.md):
- The next tier is the both-backticked sub-tier of the
  df 39..54 band tier of the gated shared-surface
  residual left by compiler31: pairs sharing a
  df 39..54 surface token (on the current spec the
  single token K:グリフ, df 54; J:場合, df 68, is the
  only dictionary token above 54), sharing no df 2..38
  surface token, no backtick token and no thEmit code,
  with BOTH sides backticked (main 403 / ambiguous
  303).  Alternatives measured on the compiler31
  residual (main 3521 / ambiguous 677): the whole
  df 39..54 glyph band is main 738 / ambiguous 303
  (the token-less-side remainder, main 335 /
  ambiguous 0, stays in the residual; on the
  ambiguous side every glyph-band pair is already
  both-backticked, the token-less remainder being the
  ambiguous overflow channel), the df 39..68 case
  band is main 2800 / ambiguous 578, and the
  eligible-df 0..1 layer (all shared tokens of
  eligible df 0..1) is main 721 / ambiguous 99
  (df 0 only 671/74, the rest 50/25).  The eligible
  layer is not taken here: the Lean rows carry no
  df 0..1 surface dictionary (1981 such tokens occur
  in clauses/segments), so enumerating it needs a
  representation change (new dictionary and row
  field), not a mask; the both-backticked glyph
  sub-tier is mask-only, follows the compiler23
  token-less-gate split, and is close to the
  established one-round scale.  Enumerated in Lean
  as gatedBand6SurfaceCandidatePairs /
  ambGatedBand6SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at the lower
  band edge (df 38 -> 39 enters from the df 19..38
  tier) and at the upper edge (df 54 -> 55 leaves
  for the remaining gated residual, main 3118 /
  ambiguous 374, now exactly the pairs sharing no
  df 2..38 dictionary token and not both-backticked
  sharing a df 39..54 token), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself
  is unchanged: these pairs are separate enumerated
  lists, not merged into the overflow channel.

Compiler round 33 extension outside candidate generation
(reports/compiler33-k08.md):
- The next tier is the token-less-side remainder of
  the df 39..54 band tier of the gated shared-surface
  residual left by compiler32: pairs sharing a
  df 39..54 surface token (on the current spec the
  single token K:グリフ, df 54; J:場合, df 68, is the
  only dictionary token above 54), sharing no
  df 2..38 surface token, no backtick token and no
  thEmit code, with at least one token-less side and
  at least one coded side (main 335 / ambiguous 0).
  This completes the df 39..54 band tier: the whole
  band is main 738 = compiler32 both-backticked 403
  + this coded token-less-side remainder 335, and
  ambiguous 303 = compiler32 303 + 0 (the ambiguous
  token-less remainder is the ambiguous overflow
  channel whatever the clause side's coding, so
  there is no ambiguous list in this slice; a
  both-code-less token-less-side main pair sharing
  only df > 5 tokens is likewise the main overflow
  channel, adjudicated there by the adjword signal).
  Alternatives measured on the compiler32 residual
  (main 3118 / ambiguous 374): the case-word sharing
  pairs (J:場合, df 68) are main 2093 / ambiguous
  275, whose both-backticked part alone is main
  508 / ambiguous 275 (783 in total, above one-round
  scale and needing a further split), and the
  eligible-df 0..1 layer is main 721 / ambiguous 99
  (df 0 only 671/74, the rest 50/25), still needing
  a representation change (no df 0..1 surface
  dictionary in the Lean rows), not a mask.  This
  remainder is mask-only (the existing
  surfaceBand6Mask plus the objTokenCount and
  thEmit/thMention gates already in the rows) and
  closes the glyph band, so it is taken first.
  Enumerated in Lean as
  gatedBand6TokenlessSurfaceCandidatePairs (main
  only) and adjudicated (confirmed contradictions 0
  in that slice).  Membership is df-boundary
  dependent at both band edges (df 38 -> 39 enters
  from the df 19..38 tier, df 54 -> 55 leaves for
  the remaining gated residual, main 2783 /
  ambiguous 374, now exactly the pairs sharing no
  df 2..54 dictionary token, only df > 54 and/or
  eligible-df 0..1 surface tokens), which stays
  UNADJUDICATED, as do share-nothing same-section /
  different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself
  is unchanged: these pairs are a separate enumerated
  list, not merged into the overflow channel.

Compiler round 34 extension outside candidate generation
(reports/compiler34-k08.md):
- The next tier is the both-backticked sub-tier of the
  df > 54 band tier of the gated shared-surface
  residual left by compiler33: pairs sharing a df > 54
  surface token (on the current spec the single token
  J:場合, df 68, the only dictionary token above 54),
  sharing no df 2..54 surface token, no backtick token
  and no thEmit code, with BOTH sides backticked
  (main 508 / ambiguous 275).  Alternatives measured
  on the compiler33 residual (main 2783 / ambiguous
  374): the whole case-word sharing set is main 2062 /
  ambiguous 275 (the token-less-side remainder, main
  1554 / ambiguous 0, all coded on at least one side,
  stays in the residual; on the ambiguous side every
  case-word pair is already both-backticked, the
  token-less remainder being the ambiguous overflow
  channel), and the eligible-df 0..1 layer is main
  721 / ambiguous 99 (df 0 only 671/74, the rest
  50/25; only 53 distinct shared tokens, but a general
  enumeration still needs the full df 0..1 surface
  dictionary, 1981 tokens occurring in clauses /
  segments, and a new row field -- a representation
  change whose large-mask decide cost lands on a Lean
  compile that already OOM-killed at compiler33).
  The both-backticked case sub-tier is mask-only (the
  new surfaceBand7Mask inside the existing overflow
  mask, plus the objTokenCount gate already in the
  rows), follows the compiler32 token-less-gate
  split, and its adjudication load is 10 main mustNot
  groups / 10 ambiguous segments despite 783 pairs.
  Enumerated in Lean as gatedBand7SurfaceCandidatePairs
  / ambGatedBand7SurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership is df-boundary dependent at the lower
  band edge only (df 54 -> 55 enters from the
  df 39..54 tier; the band has no upper edge, so a
  future df > 54 token enters this tier rather than
  a new residual).  The remaining gated residual
  (main 2275 / ambiguous 99) is then exactly the
  pairs sharing no df 2..54 dictionary token and not
  both-backticked sharing a df > 54 token: the
  token-less-side case-word remainder main 1554 /
  ambiguous 0 plus the eligible-df 0..1 layer main
  721 / ambiguous 99, which stays UNADJUDICATED, as
  do share-nothing same-section / different-section
  pairs, bare marker-less duties, ambiguous forms
  inside marked segments and may/should pairings.
  Candidate generation itself is unchanged: these
  pairs are separate enumerated lists, not merged
  into the overflow channel.

Compiler round 35 extension outside candidate generation
(reports/compiler35-k08.md):
- The next tier is the must-side token-less sub-tier of
  the token-less-side remainder of the df > 54 band
  tier left by compiler34: pairs sharing a df > 54
  surface token (on the current spec the single token
  J:場合, df 68), sharing no df 2..54 surface token,
  no backtick token and no thEmit code, with the MUST
  side token-less (the mustNot side backticked or
  token-less) and at least one coded side (main 539 /
  ambiguous 0; there is no ambiguous list, the
  ambiguous case-word pairs being already exhausted
  by the compiler34 both-backticked sub-tier and an
  ambiguous token-less-side pair being the ambiguous
  overflow channel).  Alternatives measured on the
  compiler34 residual (main 2275 / ambiguous 99):
  the whole token-less-side case remainder is main
  1554 (must backticked / mustNot token-less 1015,
  must token-less / mustNot backticked 182, both
  token-less 357; coded must-only 665 / mustNot-only
  432 / both coded 457), and the eligible-df 0..1
  layer is main 721 / ambiguous 99, still needing a
  representation change (no df 0..1 surface
  dictionary in the Lean rows), not a mask.  The
  must-side token-less sub-tier is mask-only (the
  existing surfaceBand7Mask plus the objTokenCount
  and thEmit/thMention gates already in the rows),
  follows the compiler32/34 token-less-gate split
  one level further, and its adjudication load is
  32 must members / 29 mustNot groups for 539 pairs.
  Enumerated in Lean as
  gatedBand7MustTokenlessSurfaceCandidatePairs
  (main only) and adjudicated (confirmed
  contradictions 0 in that slice).  Membership is
  df-boundary dependent at the lower band edge only
  (df 54 -> 55 enters from the df 39..54 tier; the
  band has no upper edge).  The split arithmetic is
  token-less-side case remainder main 1554 = this
  slice 539 + must-backticked / mustNot-token-less
  remainder 1015, ambiguous 0 = 0 + 0.  The
  remaining gated residual (main 1736 / ambiguous
  99) is then exactly the pairs sharing no df 2..54
  dictionary token and neither both-backticked nor
  must-side token-less sharing a df > 54 token: the
  must-backticked / mustNot-token-less case
  remainder main 1015 / ambiguous 0 plus the
  eligible-df 0..1 layer main 721 / ambiguous 99,
  which stays UNADJUDICATED, as do share-nothing
  same-section / different-section pairs, bare
  marker-less duties, ambiguous forms inside marked
  segments and may/should pairings.  Candidate
  generation itself is unchanged: these are separate
  enumerated lists, not merged into the overflow
  channel.

Compiler round 36 extension outside candidate generation
(reports/compiler36-k08.md):
- The next tier is the coded-must-only sub-tier of the
  must-backticked / mustNot-token-less remainder of
  the df > 54 band tier left by compiler35: pairs
  sharing a df > 54 surface token (on the current
  spec the single token J:場合, df 68), sharing no
  df 2..54 surface token, no backtick token and no
  thEmit code, with the MUST side backticked and
  coded (thEmit or thMention non-empty) and the
  mustNot side token-less and code-less (main 475 /
  ambiguous 0; there is no ambiguous list, the
  ambiguous case-word pairs being already exhausted
  by the compiler34 both-backticked sub-tier and an
  ambiguous token-less-side pair being the ambiguous
  overflow channel).  Alternatives measured on the
  compiler35 residual (main 1736 / ambiguous 99):
  the whole must-backticked / mustNot-token-less
  case remainder is main 1015 (must 80 / mustNot 19;
  coded must-only 475 with must 46 / mustNot 11,
  coded mustNot-only 234, both coded 306, so the
  mustNot-coded remainder is 540), and the
  eligible-df 0..1 layer is main 721 / ambiguous 99,
  still needing a representation change (no df 0..1
  surface dictionary in the Lean rows; 1981 such
  tokens, a new row field and large-mask decide
  cost on a Lean compile that timed out at 600s in
  compiler35), not a mask.  The coded-must-only
  sub-tier is mask-only (the existing
  surfaceBand7Mask plus the objTokenCount and
  thEmit/thMention gates already in the rows),
  follows the compiler32/34/35 gate split one level
  further, and its adjudication load is 46 must
  members / 11 mustNot groups for 475 pairs.
  Enumerated in Lean as
  gatedBand7MustCodedOnlySurfaceCandidatePairs
  (main only) and adjudicated (confirmed
  contradictions 0 in that slice).  Membership is
  df-boundary dependent at the lower band edge only
  (df 54 -> 55 enters from the df 39..54 tier; the
  band has no upper edge).  The split arithmetic is
  must-backticked / mustNot-token-less case
  remainder main 1015 = this slice 475 +
  mustNot-coded remainder 540, ambiguous 0 = 0 + 0.
  The remaining gated residual (main 1261 /
  ambiguous 99) is then exactly the pairs sharing
  no df 2..54 dictionary token and neither
  both-backticked, must-side token-less nor
  coded-must-only sharing a df > 54 token: the
  mustNot-coded case remainder main 540 /
  ambiguous 0 plus the eligible-df 0..1 layer main
  721 / ambiguous 99, which stays UNADJUDICATED, as
  do share-nothing same-section / different-section
  pairs, bare marker-less duties, ambiguous forms
  inside marked segments and may/should pairings.
  Candidate generation itself is unchanged: these
  are separate enumerated lists, not merged into
  the overflow channel.

Compiler round 37 extension outside candidate generation
(reports/compiler37-k08.md):
- The next tier is the mustNot-coded remainder of the
  must-backticked / mustNot-token-less remainder of the
  df > 54 band tier left by compiler36: pairs sharing a
  df > 54 surface token (on the current spec the single
  token J:場合, df 68), sharing no df 2..54 surface
  token, no backtick token and no thEmit code, with the
  MUST side backticked and the mustNot side token-less
  and coded (thEmit or thMention non-empty; coded
  mustNot-only 234 plus both coded 306; main 540 /
  ambiguous 0; there is no ambiguous list, the
  ambiguous case-word pairs being already exhausted by
  the compiler34 both-backticked sub-tier and an
  ambiguous token-less-side pair being the ambiguous
  overflow channel).  This completes the df > 54 band
  tier: the whole band is main 2062 = compiler34 508 +
  compiler35 539 + compiler36 475 + this remainder 540,
  ambiguous 275 = compiler34 275 + 0 + 0 + 0, and the
  must-backticked / mustNot-token-less case remainder
  splits as main 1015 = compiler36 475 + this slice
  540, ambiguous 0 = 0 + 0.  The eligible-df 0..1 layer
  (main 721 / ambiguous 99) is deferred again: it still
  needs a representation change (no df 0..1 surface
  dictionary in the Lean rows; 1981 such tokens, a new
  row field and large-mask decide cost), not a mask.
  This remainder is mask-only (the existing
  surfaceBand7Mask plus the objTokenCount and
  thEmit/thMention gates already in the rows), follows
  the compiler32/34/35/36 gate split to its end, and
  its adjudication load is 80 must members / 8 mustNot
  groups for 540 pairs.  Enumerated in Lean as
  gatedBand7MustNotCodedSurfaceCandidatePairs (main
  only) and adjudicated (confirmed contradictions 0 in
  that slice).  Membership is df-boundary dependent at
  the lower band edge only (df 54 -> 55 enters from the
  df 39..54 tier; the band has no upper edge).  The
  remaining gated residual (main 721 / ambiguous 99)
  is then exactly the eligible-df 0..1 layer: pairs
  sharing no df 2..54 dictionary token and no df > 54
  token, only eligible-df 0..1 surface tokens, which
  stays UNADJUDICATED, as do share-nothing same-section
  / different-section pairs, bare marker-less duties,
  ambiguous forms inside marked segments and
  may/should pairings.  Candidate generation itself is
  unchanged: these pairs are a separate enumerated
  list, not merged into the overflow channel.

Compiler round 38 extension outside candidate generation
(reports/compiler38-k08.md):
- The last gated tier is the eligible-df 0..1 layer left
  by compiler37: pairs sharing only eligible-df 0..1
  surface tokens (no df >= 2 surface token, no backtick
  token, no thEmit code; main 721 / ambiguous 99, df 0
  only 671/74, the rest 50/25; main must 67 / mustNot 47
  groups, ambiguous 28 segments / 71 clause members).
  This round takes the representation change the layer
  was deferred for, in bounded form: the new dictionary
  gatedLowSurfaceTokenNames holds only the eligible-df
  0..1 surface tokens that occur on both sides of an
  opposite-modality pair universe (live must and live
  mustNot, or an ambiguous segment and an opposite live
  clause; 167 tokens on the current spec, against 1981
  eligible-df 0..1 tokens in clauses/segments overall),
  and each clause/ambiguous row gains a
  gatedLowSurfaceTokenMask field over it.  A token
  shared by such a pair occurs on both sides by
  definition, so the bounded dictionary loses no shared
  token; tokens occurring on one side only can never be
  shared and need no bit.  Enumerated in Lean as
  gatedLowSurfaceCandidatePairs /
  ambGatedLowSurfaceCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).  The
  gated shared-surface category (main 6833 / ambiguous
  1100) is then fully partitioned into enumerated
  slices, residual main 0 / ambiguous 0; share-nothing
  same-section / different-section pairs, bare
  marker-less duties, ambiguous forms inside marked
  segments and may/should pairings stay UNADJUDICATED.
  Membership is df-boundary dependent at the df 1 -> 2
  edge (a shared token crossing into df 2..5 moves the
  pair into a surface channel or an earlier gated
  slice) and the dictionary itself is regenerated from
  the spec.  Candidate generation itself is unchanged:
  these pairs are separate enumerated lists, not merged
  into the overflow channel.

Compiler round 39 extension outside candidate generation
(reports/compiler39-k08.md):
- The thEmit-sharing category of the compiler22 outside
  partition is enumerated in Lean as
  thEmitCandidatePairs (main 28 / ambiguous 0 outside
  the existing channels): live must x mustNot pairs
  sharing a thEmit diagnostic code.  Both sides are
  coded by construction, so no such pair is in a
  code-less channel; the ambiguous thEmit-sharing
  pairs (8) are already in the round-9 strong channel
  (ambCandidatePairs), so the ambiguous side of the
  category is empty by construction, not hard-coded
  empty.  Membership uses no df threshold.  Adjudicated
  in compiler round 39 (confirmed contradictions 0 in
  that slice).
- Ambiguous forms inside already-marked segments,
  counted but not inventoried since round 9, are now
  inventoried as markedAmbSegments (23 segments, 24
  ambiguous-form occurrences; one segment carries both
  a できる and a できない form, priority kind
  ambProhib) and adjudicated against the co-occurring
  marked clause(s) of the same segment (27 clause
  rows; confirmed contradictions 0 in that slice).
  The co-occurring main clause(s) already enter the
  pair universes above; the ambiguous form is NOT
  separately paired against opposite-modality clauses
  elsewhere, so this closes the segment-level
  inventory, not a new pair universe.  Share-nothing
  same-section / different-section pairs, bare
  marker-less duties and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 40 extension outside candidate generation
(reports/compiler40-k08.md):
- The next share-nothing proximity tier after the
  compiler22 same-line tier: pairs sharing no surface
  token, backtick token or thEmit code, in the same
  section at line distance 1..2 (main 194 / ambiguous
  53), enumerated in Lean as
  shareNothingNearCandidatePairs /
  ambShareNothingNearCandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  The compiler22
  same-line tier (main 87 / ambiguous 23, adjudicated
  there) is now also enumerated in Lean as
  shareNothingSameLineCandidatePairs /
  ambShareNothingSameLineCandidatePairs: since
  compiler38 the clause/ambiguous rows jointly detect
  every shared token of an opposite-modality pair
  (specific/generic/rare partition backtick tokens;
  surface/overflow masks cover eligible-df >= 2
  surface tokens; the gatedLow mask covers
  eligible-df 0..1 surface tokens occurring on both
  sides of an opposite-modality universe, and a
  shared token occurs on both sides by definition),
  so the share-nothing predicate is Lean-expressible
  without a representation change.  Share-nothing
  same-section pairs at line distance >= 3 (main
  1532 / ambiguous 338), share-nothing
  different-section pairs, bare marker-less duties,
  the marked ambiguous form as an independent
  obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 41 extension outside candidate generation
(reports/compiler41-k08.md):
- The next share-nothing proximity tier after the
  compiler40 distance 1..2 tier: pairs sharing no
  surface token, backtick token or thEmit code, in the
  same section at line distance 3..6 (main 307 /
  ambiguous 87), enumerated in Lean as
  shareNothingDist36CandidatePairs /
  ambShareNothingDist36CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 3 remainder (main 1532 /
  ambiguous 338): distance 3..4 is main 167 /
  ambiguous 56, distance 3..5 is main 216 / ambiguous
  71, distance 3..6 is main 307 / ambiguous 87 (394
  pairs, taken here), distance 3..8 is main 392 /
  ambiguous 107.  Share-nothing same-section pairs at
  line distance >= 7 (main 1225 / ambiguous 251),
  share-nothing different-section pairs, bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 42 extension outside candidate generation
(reports/compiler42-k08.md):
- The next share-nothing proximity tier after the
  compiler41 distance 3..6 tier: pairs sharing no
  surface token, backtick token or thEmit code, in the
  same section at line distance 7..20 (main 318 /
  ambiguous 79), enumerated in Lean as
  shareNothingDist720CandidatePairs /
  ambShareNothingDist720CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 7 remainder (main 1225 /
  ambiguous 251): distance 7..10 is main 171 /
  ambiguous 32, distance 7..12 is main 210 /
  ambiguous 42, distance 7..14 is main 255 /
  ambiguous 50, distance 7..16 is main 269 /
  ambiguous 56, distance 7..20 is main 318 /
  ambiguous 79 (397 pairs, taken here, the same scale
  as the compiler41 distance 3..6 slice).  Share-nothing
  same-section pairs at line distance >= 21 (main 907 /
  ambiguous 172), share-nothing different-section
  pairs, bare marker-less duties, the marked ambiguous
  form as an independent obligation and may/should
  pairings stay UNADJUDICATED.  Candidate generation
  itself is unchanged.

Compiler round 43 extension outside candidate generation
(reports/compiler43-k08.md):
- The next share-nothing proximity tier after the
  compiler42 distance 7..20 tier: pairs sharing no
  surface token, backtick token or thEmit code, in the
  same section at line distance 21..34 (main 320 /
  ambiguous 86), enumerated in Lean as
  shareNothingDist2134CandidatePairs /
  ambShareNothingDist2134CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 21 remainder (main 907 /
  ambiguous 172): distance 21..25 is main 87 /
  ambiguous 29, distance 21..30 is main 220 /
  ambiguous 67, distance 21..32 is main 266 /
  ambiguous 78, distance 21..34 is main 320 /
  ambiguous 86 (406 pairs, taken here, the same scale
  as the compiler42 distance 7..20 slice), distance
  21..40 is main 467 / ambiguous 114.  Share-nothing
  same-section pairs at line distance >= 35 (main 587 /
  ambiguous 86), share-nothing different-section
  pairs, bare marker-less duties, the marked ambiguous
  form as an independent obligation and may/should
  pairings stay UNADJUDICATED.  Candidate generation
  itself is unchanged.

Compiler round 44 extension outside candidate generation
(reports/compiler44-k08.md):
- The next share-nothing proximity tier after the
  compiler43 distance 21..34 tier: pairs sharing no
  surface token, backtick token or thEmit code, in the
  same section at line distance 35..60 (main 334 /
  ambiguous 74), enumerated in Lean as
  shareNothingDist3560CandidatePairs /
  ambShareNothingDist3560CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 35 remainder (main 587 /
  ambiguous 86): distance 35..40 is main 147 /
  ambiguous 28, distance 35..45 is main 252 /
  ambiguous 39, distance 35..48 is main 296 /
  ambiguous 63, distance 35..52 is main 319 /
  ambiguous 72, distance 35..60 is main 334 /
  ambiguous 74 (408 pairs, taken here, the same scale
  as the compiler43 distance 21..34 slice).
  Share-nothing same-section pairs at line distance
  >= 61 (main 253 / ambiguous 12), share-nothing
  different-section pairs, bare marker-less duties, the
  marked ambiguous form as an independent obligation
  and may/should pairings stay UNADJUDICATED.
  Candidate generation itself is unchanged.

Compiler round 45 extension outside candidate generation
(reports/compiler45-k08.md):
- The final share-nothing same-section proximity tier
  after the compiler44 distance 35..60 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in the same section at line distance >= 61
  (main 253 / ambiguous 12), enumerated in Lean as
  shareNothingDist61PlusCandidatePairs /
  ambShareNothingDist61PlusCandidatePairs and
  adjudicated (confirmed contradictions 0 in that
  slice).  Membership uses no df threshold.  This
  exhausts the share-nothing same-section category
  (same-line + distance 1..2 + 3..6 + 7..20 + 21..34
  + 35..60 + >= 61 = main 1726 / ambiguous 391, the
  compiler22 nothing_same_section category).
  Share-nothing different-section pairs, bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 46 extension outside candidate generation
(reports/compiler46-k08.md):
- The first share-nothing different-section proximity
  tier after the same-section category was exhausted
  at compiler45: pairs sharing no surface token,
  backtick token or thEmit code, in different sections
  at line distance 1..20 (main 386 / ambiguous 74;
  measured distance 3..20 on the current spec, with no
  distance 1..2 pair), enumerated in Lean as
  shareNothingDiffNear20CandidatePairs /
  ambShareNothingDiffNear20CandidatePairs and
  adjudicated (confirmed contradictions 0 in that
  slice).  Membership uses no df threshold.  Slice
  selection was measured on the different-section
  remainder (main 46086 / ambiguous 12741): distance
  1..6 is main 43 / ambiguous 20, distance 1..10 is
  main 117 / ambiguous 30, distance 1..15 is main 232
  / ambiguous 51, distance 1..20 is main 386 /
  ambiguous 74 (460 pairs, taken here), distance
  21..34 alone is main 363 / ambiguous 86.  The
  same-line tier is already enumerated/adjudicated
  separately, so distance 0 is excluded here.
  Share-nothing different-section pairs at line
  distance >= 21 (main 45700 / ambiguous 12667), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 47 extension outside candidate generation
(reports/compiler47-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler46 distance 1..20 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 21..34
  (main 363 / ambiguous 86), enumerated in Lean as
  shareNothingDiff2134CandidatePairs /
  ambShareNothingDiff2134CandidatePairs and
  adjudicated (confirmed contradictions 0 in that
  slice).  Membership uses no df threshold.  Slice
  selection was measured on the distance >= 21
  remainder (main 45700 / ambiguous 12667): distance
  21..34 is main 363 / ambiguous 86 (449 pairs, taken
  here, the same scale as the compiler46 slice and
  reusing the compiler43 distance-34 boundary),
  distance 35..60 alone is main 989 / ambiguous 291.
  Share-nothing different-section pairs at line
  distance >= 35 (main 45337 / ambiguous 12581), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 48 extension outside candidate generation
(reports/compiler48-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler47 distance 21..34 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 35..44
  (main 350 / ambiguous 114), enumerated in Lean as
  shareNothingDiff3544CandidatePairs /
  ambShareNothingDiff3544CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 35 remainder (main 45337 /
  ambiguous 12581): distance 35..40 is main 202 /
  ambiguous 56, distance 35..42 is main 279 /
  ambiguous 85, distance 35..44 is main 350 /
  ambiguous 114 (464 pairs, taken here, the same scale
  as the compiler47 slice), distance 35..48 is main 493 /
  ambiguous 158, distance 35..60 is main 989 /
  ambiguous 291.
  Share-nothing different-section pairs at line
  distance >= 45 (main 44987 / ambiguous 12467), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 49 extension outside candidate generation
(reports/compiler49-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler48 distance 35..44 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 45..54
  (main 377 / ambiguous 108), enumerated in Lean as
  shareNothingDiff4554CandidatePairs /
  ambShareNothingDiff4554CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 45 remainder (main 44987 /
  ambiguous 12467): distance 45..50 is main 224 /
  ambiguous 74, distance 45..52 is main 303 /
  ambiguous 90, distance 45..54 is main 377 /
  ambiguous 108 (485 pairs, taken here, the same scale
  as the compiler48 slice), distance 45..56 is main 467 /
  ambiguous 128, distance 45..60 is main 639 /
  ambiguous 177.
  Share-nothing different-section pairs at line
  distance >= 55 (main 44610 / ambiguous 12359), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 50 extension outside candidate generation
(reports/compiler50-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler49 distance 45..54 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 55..63
  (main 356 / ambiguous 114), enumerated in Lean as
  shareNothingDiff5563CandidatePairs /
  ambShareNothingDiff5563CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 55 remainder (main 44610 /
  ambiguous 12359): distance 55..60 is main 262 /
  ambiguous 69, distance 55..62 is main 315 /
  ambiguous 106, distance 55..63 is main 356 /
  ambiguous 114 (470 pairs, taken here, the same scale
  as the compiler49 slice), distance 55..64 is main 398 /
  ambiguous 130, distance 55..70 is main 697 /
  ambiguous 203.
  Share-nothing different-section pairs at line
  distance >= 64 (main 44254 / ambiguous 12245), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 51 extension outside candidate generation
(reports/compiler51-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler50 distance 55..63 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 64..71
  (main 378 / ambiguous 98), enumerated in Lean as
  shareNothingDiff6471CandidatePairs /
  ambShareNothingDiff6471CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 64 remainder (main 44254 /
  ambiguous 12245): distance 64..70 is main 341 /
  ambiguous 89, distance 64..71 is main 378 /
  ambiguous 98 (476 pairs, taken here, the same scale
  as the compiler50 slice), distance 64..72 is main 414 /
  ambiguous 111, distance 64..75 is main 547 /
  ambiguous 139.
  Share-nothing different-section pairs at line
  distance >= 72 (main 43876 / ambiguous 12147), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 52 extension outside candidate generation
(reports/compiler52-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler51 distance 64..71 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 72..79
  (main 349 / ambiguous 90), enumerated in Lean as
  shareNothingDiff7279CandidatePairs /
  ambShareNothingDiff7279CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 72 remainder (main 43876 /
  ambiguous 12147): distance 72..78 is main 309 /
  ambiguous 74, distance 72..79 is main 349 /
  ambiguous 90 (439 pairs, taken here, the same scale
  as the compiler51 slice), distance 72..80 is main 400 /
  ambiguous 99, distance 72..81 is main 441 /
  ambiguous 115.
  Share-nothing different-section pairs at line
  distance >= 80 (main 43527 / ambiguous 12057), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 53 extension outside candidate generation
(reports/compiler53-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler52 distance 72..79 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 80..86
  (main 336 / ambiguous 113), enumerated in Lean as
  shareNothingDiff8086CandidatePairs /
  ambShareNothingDiff8086CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 80 remainder (main 43527
  / ambiguous 12057): distance 80..85 is main 273 /
  ambiguous 102, distance 80..86 is main 336 /
  ambiguous 113 (449 pairs, taken here, the same scale
  as the compiler52 slice), distance 80..87 is main
  375 / ambiguous 123, distance 80..88 is main 401 /
  ambiguous 134.
  Share-nothing different-section pairs at line
  distance >= 87 (main 43191 / ambiguous 11944), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 54 extension outside candidate generation
(reports/compiler54-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler53 distance 80..86 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 87..95
  (main 317 / ambiguous 139), enumerated in Lean as
  shareNothingDiff8795CandidatePairs /
  ambShareNothingDiff8795CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 87 remainder (main 43191
  / ambiguous 11944): distance 87..93 is main 237 /
  ambiguous 112, distance 87..94 is main 274 /
  ambiguous 125, distance 87..95 is main 317 /
  ambiguous 139 (456 pairs, taken here, the same scale
  as the compiler53 slice), distance 87..96 is main
  351 / ambiguous 147.
  Share-nothing different-section pairs at line
  distance >= 96 (main 42874 / ambiguous 11805), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 55 extension outside candidate generation
(reports/compiler55-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler54 distance 87..95 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 96..104
  (main 362 / ambiguous 115), enumerated in Lean as
  shareNothingDiff96104CandidatePairs /
  ambShareNothingDiff96104CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 96 remainder (main 42874
  / ambiguous 11805): distance 96..102 is main 281 /
  ambiguous 88, distance 96..103 is main 329 /
  ambiguous 100, distance 96..104 is main 362 /
  ambiguous 115 (477 pairs, taken here, within the
  400..500 one-round scale), distance 96..105 is main
  380 / ambiguous 132 (512 pairs, over the scale).
  Share-nothing different-section pairs at line
  distance >= 105 (main 42512 / ambiguous 11690), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 56 extension outside candidate generation
(reports/compiler56-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler55 distance 96..104 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 105..112
  (main 364 / ambiguous 116), enumerated in Lean as
  shareNothingDiff105112CandidatePairs /
  ambShareNothingDiff105112CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 105 remainder (main 42512
  / ambiguous 11690): distance 105..110 is main 236 /
  ambiguous 80, distance 105..111 is main 272 /
  ambiguous 90, distance 105..112 is main 364 /
  ambiguous 116 (480 pairs, taken here, within the
  400..500 one-round scale), distance 105..113 is main
  406 / ambiguous 123 (529 pairs, over the scale).
  Share-nothing different-section pairs at line
  distance >= 113 (main 42148 / ambiguous 11574), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 57 extension outside candidate generation
(reports/compiler57-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler56 distance 105..112 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 113..121
  (main 373 / ambiguous 94), enumerated in Lean as
  shareNothingDiff113121CandidatePairs /
  ambShareNothingDiff113121CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 113 remainder (main 42148 /
  ambiguous 11574): distance 113..120 is main 338 /
  ambiguous 86 (424 pairs, below the roughly 440..490
  one-round scale), distance 113..121 is main 373 /
  ambiguous 94 (467 pairs, taken here), distance
  113..122 is main 406 / ambiguous 107 (513 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 122 (main 41775 / ambiguous 11480), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 58 extension outside candidate generation
(reports/compiler58-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler57 distance 113..121 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 122..130
  (main 357 / ambiguous 103), enumerated in Lean as
  shareNothingDiff122130CandidatePairs /
  ambShareNothingDiff122130CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 122 remainder (main 41775
  / ambiguous 11480): distance 122..129 is main 339 /
  ambiguous 94 (433 pairs, below the roughly 450..480
  one-round scale), distance 122..130 is main 357 /
  ambiguous 103 (460 pairs, taken here), distance
  122..131 is main 394 / ambiguous 116 (510 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 131 (main 41418 / ambiguous 11377), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 59 extension outside candidate generation
(reports/compiler59-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler58 distance 122..130 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 131..139
  (main 369 / ambiguous 113), enumerated in Lean as
  shareNothingDiff131139CandidatePairs /
  ambShareNothingDiff131139CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 131 remainder (main 41418
  / ambiguous 11377): distance 131..138 is main 325 /
  ambiguous 99 (424 pairs, below the roughly 450..480
  one-round scale), distance 131..139 is main 369 /
  ambiguous 113 (482 pairs, taken here; 2 over the
  scale but closer than stopping at 138), distance
  131..140 is main 391 / ambiguous 120 (511 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 140 (main 41049 / ambiguous 11264), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 62 extension outside candidate generation
(reports/compiler62-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler59 distance 131..139 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 140..151
  (main 376 / ambiguous 83), enumerated in Lean as
  shareNothingDiff140151CandidatePairs /
  ambShareNothingDiff140151CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 140 remainder (main 41049
  / ambiguous 11264): distance 140..150 is main 353 /
  ambiguous 74 (427 pairs, below the roughly 450..480
  one-round scale), distance 140..151 is main 376 /
  ambiguous 83 (459 pairs, taken here), distance
  140..152 is main 418 / ambiguous 89 (507 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 152 (main 40673 / ambiguous 11181), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 63 extension outside candidate generation
(reports/compiler63-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler62 distance 140..151 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 152..161
  (main 346 / ambiguous 118), enumerated in Lean as
  shareNothingDiff152161CandidatePairs /
  ambShareNothingDiff152161CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 152 remainder (main 40673
  / ambiguous 11181): distance 152..160 is main 303 /
  ambiguous 104 (407 pairs, below the roughly 450..480
  one-round scale), distance 152..161 is main 346 /
  ambiguous 118 (464 pairs, taken here), distance
  152..162 is main 405 / ambiguous 124 (529 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 162 (main 40327 / ambiguous 11063), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 64 extension outside candidate generation
(reports/compiler64-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler63 distance 152..161 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 162..169
  (main 326 / ambiguous 124), enumerated in Lean as
  shareNothingDiff162169CandidatePairs /
  ambShareNothingDiff162169CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 162 remainder (main 40327
  / ambiguous 11063): distance 162..168 is main 274 /
  ambiguous 108 (382 pairs, below the roughly 400..500
  one-round scale), distance 162..169 is main 326 /
  ambiguous 124 (450 pairs, taken here), distance
  162..170 is main 370 / ambiguous 142 (512 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 170 (main 40001 / ambiguous 10939), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 65 extension outside candidate generation
(reports/compiler65-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler64 distance 162..169 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 170..176
  (main 370 / ambiguous 102), enumerated in Lean as
  shareNothingDiff170176CandidatePairs /
  ambShareNothingDiff170176CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 170 remainder (main 40001
  / ambiguous 10939): distance 170..175 is main 317 /
  ambiguous 90 (407 pairs, below the roughly 450
  one-round scale), distance 170..176 is main 370 /
  ambiguous 102 (472 pairs, taken here), distance
  170..177 is main 419 / ambiguous 126 (545 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 177 (main 39631 / ambiguous 10837), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

Compiler round 66 extension outside candidate generation
(reports/compiler66-k08.md):
- The next share-nothing different-section proximity
  tier after the compiler65 distance 170..176 tier: pairs
  sharing no surface token, backtick token or thEmit
  code, in different sections at line distance 177..183
  (main 417 / ambiguous 80), enumerated in Lean as
  shareNothingDiff177183CandidatePairs /
  ambShareNothingDiff177183CandidatePairs and adjudicated
  (confirmed contradictions 0 in that slice).
  Membership uses no df threshold.  Slice selection was
  measured on the distance >= 177 remainder (main 39631
  / ambiguous 10837): distance 177..182 is main 366 /
  ambiguous 77 (443 pairs, below the roughly 450..500
  one-round scale), distance 177..183 is main 417 /
  ambiguous 80 (497 pairs, taken here), distance
  177..184 is main 467 / ambiguous 92 (559 pairs, over
  the scale).
  Share-nothing different-section pairs at line
  distance >= 184 (main 39214 / ambiguous 10757), bare
  marker-less duties, the marked ambiguous form as an
  independent obligation and may/should pairings stay
  UNADJUDICATED.  Candidate generation itself is
  unchanged.

This file does not prove absence of contradictions.  Subject
and condition classification are surface-lexicon lower
bounds, and no GA/freeze/completion claim is made.

Usage:
  extract_semantic71.py           regenerate the .lean file
  extract_semantic71.py --check   fail if stale w.r.t. spec
"""
import hashlib
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
OUT = os.path.join(os.path.dirname(__file__),
                   "truesharp-7.1.0-rc1-semantic71-draft.lean")
CHUNK = 50
EXCERPT_CAP = 200

HEADING = re.compile(r"^(#{2,5}) (\d+(?:\.\d+)*)\.?\s+(.*)$")
MARKERS = [
    ("mustNot", re.compile(r"MUST NOT")),
    ("must", re.compile(r"MUST(?! NOT)")),
    ("may", re.compile(r"MAY(?![A-Z])")),
    ("shouldNot", re.compile(r"SHOULD NOT")),
    ("should", re.compile(r"SHOULD(?! NOT)")),
    # Round 9: general form (any verb) of してはならない;
    # the する form is a substring case, counted once.
    ("mustNot", re.compile(r"てはならない|てはならず")),
    ("must", re.compile(r"なければならない|なければならず")),
    ("may", re.compile(r"してよい|してもよい")),
    # Round 9: continuative 禁止され、 beside 禁止される.
    ("mustNot", re.compile(r"禁止(?:される|する|だ|である|され、)")),
    ("must", re.compile(r"必須(?:である|とし|とする|だ)")),
]
# Round 9 ambiguous-form lexicon, priority order (first kind
# that matches a marker-less segment wins; one row per
# segment).  ambProhib must precede ambPermit: 許容されない
# contains the ambPermit substring 許容され.  Kind codes are
# the list indices.  These forms are NOT main modalities.
AMB_MARKERS = [
    ("ambProhib", re.compile(
        r"できない|できず|許容されない|許されない"
        r"|認められない|認めず")),
    ("ambPermit", re.compile(
        r"できる|でき、|許容(?:する|され|し)|許され"
        r"|認める|認められる")),
    ("ambDuty", re.compile(
        r"ものとする|必要(?:である|だ|とする|とし)"
        r"|義務(?:である|とする)")),
    ("ambShould", re.compile(
        r"推奨(?:される|する|され)|望ましい")),
]
AMB_OPPOSITE = {"ambProhib": "must", "ambPermit": "mustNot",
                "ambDuty": "mustNot", "ambShould": "mustNot"}
COND = re.compile(r"場合|とき|ならば|限り|においては")
ACTORS = [  # (code, pattern) first match wins
    (1, re.compile(r"コンパイラ(?:は|が|も)")),
    (2, re.compile(r"(?:適合)?実装(?:は|が|も)")),
    (3, re.compile(r"(?:字句解析器|パーサ)(?:は|が|も)")),
    (4, re.compile(r"ソース(?:コード)?(?:は|が|も)")),
    (5, re.compile(r"ユーザー(?:は|が|も)")),
]
EMIT_TAIL = re.compile(
    r"を送出|とする|を報告|として止め|へ化け|に化け|として処理|で止める")

# Round 6 subject lexicon, priority order (specific first).
# Bit i of subjectMask = SUBJECTS[i] hit; primarySubject is
# (first hit index + 1), 0 = unclassified.  Surface keywords
# over the full segment only; see module docstring for limits.
SUBJECTS = [
    ("modifyProfile", r"Modify|Replace|Keep|既存フォント|保持規則"),
    ("stabUnsafe", r"stab|unsafe|Unsafe|破壊"),
    ("fontTables", r"テーブル|cmap|GPOS|hmtx|hhea|loca|gasp|maxp|OS/2|post|name"),
    ("geometrySelector",
     r"セレクタ|幾何|輪郭|頂点|EdgeRef|PointRef|Outer|Inner|"
     r"Baseline|CapHeight|Extremes|グリフ|StemPair|HorizontalBar|VerticalPair"),
    ("tapeStorage", r"tape|Storage|CVT|tokens|メモリ|スタック|スロット"),
    ("typeUnit", r"型|単位|funits|\bpx\b|bool|void|\bint\b|キャスト|cast"),
    ("controlFunction", r"when|while|\bfor\b|\bif\b|else|ループ|分岐|関数|呼出|再帰|return"),
    ("computeArith", r"compute|算術|除算|乗算|剰余|シフト|オーバーフロー|整数"),
    ("syntaxLexical", r"字句|識別子|リテラル|予約語|コメント|構文|EBNF|演算子"),
    ("metricsResolution", r"メトリクス|advance|Phantom|ppem|UPEM|解像度|unitsPerEm"),
    ("codegenBytecode", r"バイトコード|命令|prep|fpgm|glyf|生成|合成|配置|ヒント"),
    ("diagnostic", r"診断|TH\d{3}|エラー|警告"),
    ("resourceLimit", r"上限|最大|最小|超過|資源|深度|容量|バイト数"),
    ("determinismOrder", r"決定論|順序|安定|再現|原子性"),
]
SUBJECT_RES = [(name, re.compile(pat)) for name, pat in SUBJECTS]

# Round 6 condition-facet lexicon, applied to the condition
# span only (not the whole segment).  Bit i of condMask =
# COND_FACETS[i] hit in the span.
COND_FACETS = [
    ("standalone", r"Standalone"),
    ("modify", r"Modify"),
    ("replace", r"Replace"),
    ("keepAppend", r"Keep\s*[+＋]\s*Append"),
    ("keep", r"Keep(?!\s*[+＋])"),
    ("compositeGlyph", r"複合グリフ|compose"),
    ("zeroContour", r"輪郭数\s*0|輪郭\s*0|空白グリフ|輪郭が無い|輪郭なし"),
    ("ppemWhen", r"ppem|when"),
    ("stab", r"stab"),
    ("unsafe", r"unsafe|Unsafe"),
    ("asm", r"asm"),
    ("prep", r"prep"),
    ("fpgm", r"fpgm"),
    ("glyf", r"glyf"),
    ("comparator", r"以上|以下|未満|を超|超え|上限|下限|等しい|等しく|最大|最小"),
    ("negationException", r"でない|しない|がない|なし|以外|ただし|例外|除く|除き"),
    ("overflowLimit", r"超過|オーバーフロー|上限|容量|深度"),
    ("missingAbsent", r"欠落|不在|未定義|存在しない|無い|ない"),
]
COND_FACET_RES = [(name, re.compile(pat)) for name, pat in COND_FACETS]
COND_MARKER = re.compile(r"場合|とき|ならば|限り|においては")

# Specific-object-token convention (round 6): backtick tokens
# normalized to a leading identifier/dotted name, a bracketed
# attribute, a leading-dot name, or a number; stop tokens and
# TH codes excluded.  A token is specific iff its document
# frequency among code-less must/mustNot clauses is 2..5.
TOKEN_STOP = {"0", "1", "S", "int", "bool", "px", "funits",
              "if", "else", "for", "while", "var", "val",
              "true", "false"}
SPECIFIC_DF_MAX = 5
SURFACE_DF_MAX = 5
# Round 11: band tier of the overflow signal subset.
SURFACE_BAND_DF_MAX = 8
# Compiler28: next band tier (df 9..11) of the gated
# shared-surface residual.
SURFACE_BAND2_DF_MAX = 11
# Compiler29: next band tier (df 12..16) of the gated
# shared-surface residual.
SURFACE_BAND3_DF_MAX = 16
# Compiler30: next band tier (df 17..18) of the gated
# shared-surface residual.
SURFACE_BAND4_DF_MAX = 18
# Compiler31: next band tier (df 19..38) of the gated
# shared-surface residual.
SURFACE_BAND5_DF_MAX = 38
# Compiler32: next band tier (df 39..54) of the gated
# shared-surface residual; only its both-backticked
# sub-tier is adjudicated in compiler32.
SURFACE_BAND6_DF_MAX = 54
# Compiler34: next band tier (df > 54, no upper edge) of
# the gated shared-surface residual; only its
# both-backticked sub-tier is adjudicated in compiler34.
# Compiler21: adjudicated extension of the signal subset,
# exactly the compiler12-20 test-layer slices: (adjband)
# a shared overflow token of df 9..38, (adjword) a shared
# overflow token that is one of these two words (no df
# boundary).  A df >= 39 token outside this word set stays
# in the UNADJUDICATED residual.
SURFACE_ADJUDICATED_BAND_DF_MAX = 38
ADJUDICATED_OVERFLOW_TOKENS = ("K:グリフ", "J:場合")
# Round 7 surface-token stopwords: deontic markers themselves
# and English function words; TH codes are excluded by pattern.
SURFACE_STOP = {"MUST", "NOT", "MAY", "SHOULD", "the", "and",
                "for", "with", "from", "this", "that"}


def subject_of(seg):
    mask, primary = 0, 0
    for i, (_name, pat) in enumerate(SUBJECT_RES):
        if pat.search(seg):
            mask |= 1 << i
            if primary == 0:
                primary = i + 1
    return mask, primary


def condition_span(seg):
    m = COND_MARKER.search(seg)
    return seg[:m.end()] if m else ""


def cond_of(seg):
    span = condition_span(seg)
    if not span:
        return 0, []
    mask = 0
    for i, (_name, pat) in enumerate(COND_FACET_RES):
        if pat.search(span):
            mask |= 1 << i
    nums = []
    for tok in re.findall(r"0[xX][0-9A-Fa-f]+|\d[\d,]*", span):
        try:
            v = int(tok.replace(",", ""), 0)
        except ValueError:
            continue
        if v not in nums:
            nums.append(v)
    return mask, sorted(nums)


def object_tokens(seg):
    out = set()
    for raw in re.findall(r"`([^`]{1,80})`", seg):
        t = raw.strip()
        m = re.match(r"\[[A-Za-z_][A-Za-z0-9_]*\]"
                     r"|\.[A-Za-z_][A-Za-z0-9_]*"
                     r"|[A-Za-z_][A-Za-z0-9_]*"
                     r"(?:\.[A-Za-z_][A-Za-z0-9_]*)*"
                     r"|0[xX][0-9A-Fa-f]+|\d[\d,]*", t)
        if not m:
            continue
        t = m.group(0).replace(",", "")
        if t in TOKEN_STOP or re.fullmatch(r"TH\d{3}", t) \
                or len(t) < 3:
            continue
        out.add(t)
    return out


def surface_tokens(seg):
    """Round 7 surface tokens outside backtick spans (backtick
    content is already the object-token channel): ASCII
    identifiers len>=3 (A:), hex / >=2-digit numbers (N:),
    katakana runs len>=3 (K:), kanji runs len>=2 (J:).
    Surface form only; no morphological analysis, so a run
    may merge or split a compound differently from its
    semantic term (stated limit)."""
    text = re.sub(r"`[^`]*`", " ", seg)
    out = set()
    for t in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", text):
        if t not in SURFACE_STOP \
                and not re.fullmatch(r"TH\d{3}", t):
            out.add("A:" + t)
    for t in re.findall(r"0[xX][0-9A-Fa-f]+|\d[\d,]+", text):
        out.add("N:" + t.replace(",", ""))
    for t in re.findall(r"[ァ-ヶ][ァ-ヶー]{2,}", text):
        out.add("K:" + t)
    for t in re.findall(r"[一-龥]{2,}", text):
        out.add("J:" + t)
    return out


def markers_in(text):
    out = []
    for mod, pat in MARKERS:
        for m in pat.finditer(text):
            out.append((m.start(), m.end(), mod, m.group(0)))
    out.sort()
    res, end = [], -1
    for s, e, mod, t in out:
        if s >= end:
            res.append((s, e, mod, t))
            end = e
    return res


def segments(line):
    parts, start = [], 0
    for m in re.finditer(r"。|\|", line):
        seg = line[start:m.end()] if m.group(0) == "。" \
            else line[start:m.start()]
        if seg.strip():
            parts.append(seg)
        start = m.end()
    tail = line[start:]
    if tail.strip():
        parts.append(tail)
    return parts


def th_roles(seg):
    emit, mention = set(), set()
    for m in re.finditer(r"TH(\d{3})", seg):
        code = int(m.group(1))
        if EMIT_TAIL.search(seg[m.end():m.end() + 30]):
            emit.add(code)
        else:
            mention.add(code)
    return sorted(emit), sorted(mention - emit)


def merged_markers(seg):
    """Main markers of a segment with the bilingual merge:
    a Japanese marker immediately followed by a
    parenthetical English marker of the same modality is
    ONE clause (kind 2), not two.  Returns [(modality,
    kind)] in segment order, one entry per clause row
    extract() emits for the segment."""
    ms = markers_in(seg)
    merged, skip = [], set()
    for idx, (s, e, mod, t) in enumerate(ms):
        if idx in skip:
            continue
        kind = 0 if t.isascii() else 1  # 0=en 1=ja 2=both
        if not t.isascii():
            for j in range(idx + 1, len(ms)):
                s2, _e2, mod2, t2 = ms[j]
                if (mod2 == mod and t2.isascii()
                        and s2 - e <= 14
                        and "(" in seg[e:s2]):
                    kind = 2
                    skip.add(j)
                    break
        merged.append((mod, kind))
    return merged


def extract(spec_text):
    lines = spec_text.splitlines()
    sections, sec_index = [], {}
    clauses = []
    cur_idx, cur_sec = None, None
    in_fence = False
    changelog_line = None
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                changelog_line = i
                break
            cur_sec = m.group(2)
            if cur_sec not in sec_index:
                sec_index[cur_sec] = len(sections)
                sections.append(cur_sec)
            cur_idx = sec_index[cur_sec]
            continue
        for seg in segments(line):
            merged = merged_markers(seg)
            if not merged:
                continue
            emit, mention_th = th_roles(seg)
            actor = 0
            for code, pat in ACTORS:
                if pat.search(seg):
                    actor = code
                    break
            seg_stripped = seg.strip()
            subj_mask, subj_primary = subject_of(seg)
            cond_mask, cond_nums = cond_of(seg)
            obj_tokens = object_tokens(seg)
            for mod, kind in merged:
                clauses.append(dict(
                    sec_idx=cur_idx, line=i, modality=mod, kind=kind,
                    mention=(cur_sec == "1.2"),
                    historical=("rc64 では" in seg
                                and "だった" in seg),
                    has_cond=bool(COND.search(seg)),
                    actor=actor, th_emit=emit, th_mention=mention_th,
                    excerpt=seg_stripped[:EXCERPT_CAP],
                    segment=seg_stripped,
                    subject_mask=subj_mask,
                    primary_subject=subj_primary,
                    cond_mask=cond_mask, cond_nums=cond_nums,
                    obj_tokens=obj_tokens,
                    surface_tokens=surface_tokens(seg)))
    if changelog_line is None:
        raise SystemExit("7.4 changelog heading not found")
    return changelog_line, sections, clauses


def extract_ambiguous(spec_text):
    """Round 9 ambiguous-form inventory: segments with no main
    marker, outside 1.2, carrying an AMB_MARKERS form.  One
    row per segment (priority kind).  Also returns counts of
    ambiguous forms inside already-marked segments
    (inventoried separately by marked_amb_analysis since
    compiler39) and inside 1.2, which stay outside this
    layer."""
    lines = spec_text.splitlines()
    sections, sec_index = [], {}
    amb = []
    cur_idx, cur_sec = None, None
    in_fence = False
    n_in_marked = n_in_mention = 0
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur_sec = m.group(2)
            if cur_sec not in sec_index:
                sec_index[cur_sec] = len(sections)
                sections.append(cur_sec)
            cur_idx = sec_index[cur_sec]
            continue
        for seg in segments(line):
            kind = None
            for k, (_name, pat) in enumerate(AMB_MARKERS):
                if pat.search(seg):
                    kind = k
                    break
            if kind is None:
                continue
            if markers_in(seg):
                n_in_marked += 1
                continue
            if cur_sec == "1.2":
                n_in_mention += 1
                continue
            emit, mention_th = th_roles(seg)
            actor = 0
            for code, pat in ACTORS:
                if pat.search(seg):
                    actor = code
                    break
            seg_stripped = seg.strip()
            subj_mask, subj_primary = subject_of(seg)
            cond_mask, cond_nums = cond_of(seg)
            amb.append(dict(
                sec_idx=cur_idx, line=i, amb_kind=kind,
                amb_name=AMB_MARKERS[kind][0],
                historical=("rc64 では" in seg
                            and "だった" in seg),
                has_cond=bool(COND.search(seg)),
                actor=actor, th_emit=emit, th_mention=mention_th,
                excerpt=seg_stripped[:EXCERPT_CAP],
                segment=seg_stripped,
                subject_mask=subj_mask,
                primary_subject=subj_primary,
                cond_mask=cond_mask, cond_nums=cond_nums,
                obj_tokens=object_tokens(seg),
                surface_tokens=surface_tokens(seg)))
    return amb, n_in_marked, n_in_mention


def boundary_dependent(pairs_tokens, dfmap, boundary_values):
    """Count pairs whose every shared token sits at a df
    boundary (round 10 mechanical classification): such a
    pair leaves or changes channel when one clause edit
    moves the token across the boundary.  Classification
    only; it prunes nothing."""
    return sum(1 for toks in pairs_tokens
               if toks and all(dfmap.get(t, 0) in boundary_values
                               for t in toks))


def overflow_signal(shared_over, sdf, same_line,
                    same_section=False):
    """Round 11 signal subset of surface-overflow pairs,
    extended in round 12: (band) a shared overflow token
    of df 6..8, (multi) at least two shared overflow
    tokens, (line) same spec line, (section) same spec
    section.  Returns the signal tuple; empty = residual
    (single shared token of df >= 9, different lines and
    different sections).  This selects the adjudicated
    subset; it is not a verdict on the residual."""
    sig = []
    if any(SURFACE_DF_MAX < sdf.get(t, 0) <= SURFACE_BAND_DF_MAX
           for t in shared_over):
        sig.append("band")
    if len(shared_over) >= 2:
        sig.append("multi")
    if same_line:
        sig.append("line")
    if same_section:
        sig.append("section")
    return tuple(sig)


def adjudicated_overflow_signal(shared_over, sdf):
    """Compiler21 adjudicated extension signals: (adjband)
    a shared overflow token of df 9..38 (the compiler12-18
    band slices), (adjword) a shared overflow token that
    is K:グリフ or J:場合 (the compiler19/20 word slices,
    no df boundary).  Together with overflow_signal these
    select exactly the adjudicated overflow pairs; a
    single shared token of df >= 39 outside the word set
    fires neither and stays in the UNADJUDICATED residual.
    Selecting the subset is not a verdict on any pair."""
    sig = []
    if any(SURFACE_BAND_DF_MAX < sdf.get(t, 0)
           <= SURFACE_ADJUDICATED_BAND_DF_MAX
           for t in shared_over):
        sig.append("adjband")
    if any(t in ADJUDICATED_OVERFLOW_TOKENS
           for t in shared_over):
        sig.append("adjword")
    return tuple(sig)


def overflow_subset_signal(shared_over, sdf, same_line,
                           same_section=False):
    """Signal selecting the enumerated overflow subset:
    the round-11/12 signals plus the compiler21
    adjudicated extension.  Empty = UNADJUDICATED residual
    (single shared token of df >= 39, neither adjudicated
    word, different lines and sections)."""
    return (overflow_signal(shared_over, sdf, same_line,
                            same_section)
            + adjudicated_overflow_signal(shared_over, sdf))


def overflow_partition(pairs, sdf, left, right):
    """Split overflow pairs into (round-11/12 signal
    subset, compiler21 adjudicated extension, enumerated
    subset = signal + extension, UNADJUDICATED residual).
    The four lists partition `pairs`; candidate generation
    is unchanged, pairs only move between residual and
    subset."""
    signal_pairs, adjudicated_pairs = [], []
    subset_pairs, residual_pairs = [], []
    for a, b, toks in pairs:
        same_line = left[a]["line"] == right[b]["line"]
        same_section = (left[a]["sec_idx"] is not None
                        and left[a]["sec_idx"]
                        == right[b]["sec_idx"])
        if overflow_signal(toks, sdf, same_line,
                           same_section):
            signal_pairs.append((a, b, toks))
            subset_pairs.append((a, b, toks))
        elif adjudicated_overflow_signal(toks, sdf):
            adjudicated_pairs.append((a, b, toks))
            subset_pairs.append((a, b, toks))
        else:
            residual_pairs.append((a, b, toks))
    return (signal_pairs, adjudicated_pairs, subset_pairs,
            residual_pairs)


def ambiguous_analysis(clauses, amb, analysis):
    """Round 9 strong-channel ambiguous candidates; round 10
    enumerates the weak channels and adds the rare-token
    channel (see module docstring).  Partition order:
    strong (specific token or thEmit code) > weak-generic
    (generic token only) > rare (rare token only: eligible
    df 0..1) > weak-surface (token-less side, df 2..5
    surface token only).  Round 11 enumerates the surface
    overflow in Python (pairs sharing only a df > 5 surface
    token) for classification and extracts its signal
    subset (band/multi/line/section) for Lean enumeration +
    adjudication; the residual stays counted.  Also
    annotates rareObjTokenIds on clauses
    and ambiguous rows (rare dictionary = every backtick
    object token in any clause/ambiguous segment that is
    neither specific nor generic)."""
    spec_id = {t: i for i, t in enumerate(analysis["specific"])}
    gen_id = {t: i for i, t in enumerate(analysis["generic"])}
    surf_id = {t: i for i, t in enumerate(analysis["surface"])}
    all_tokens = set()
    for c in clauses:
        all_tokens |= c["obj_tokens"]
    for a in amb:
        all_tokens |= a["obj_tokens"]
    rare = sorted(all_tokens - set(spec_id) - set(gen_id))
    rare_id = {t: i for i, t in enumerate(rare)}
    analysis["rare"] = rare
    for c in clauses:
        c["rare_obj_token_ids"] = sorted(
            rare_id[t] for t in c["obj_tokens"] if t in rare_id)
    for a in amb:
        a["specific_obj_token_ids"] = sorted(
            spec_id[t] for t in a["obj_tokens"] if t in spec_id)
        a["generic_obj_token_ids"] = sorted(
            gen_id[t] for t in a["obj_tokens"] if t in gen_id)
        a["rare_obj_token_ids"] = sorted(
            rare_id[t] for t in a["obj_tokens"] if t in rare_id)
        a["surface_token_ids"] = sorted(
            surf_id[t] for t in a["surface_tokens"]
            if t in surf_id)
        a["surface_token_mask"] = sum(
            1 << i for i in a["surface_token_ids"])
        over_id = {t: i for i, t in enumerate(
            analysis["surface_overflow_tokens"])}
        a["surface_overflow_token_mask"] = sum(
            1 << over_id[t] for t in a["surface_tokens"]
            if t in over_id)
    sdf = analysis["sdf"]
    strong, weak_generic, weak_surface, rare_pairs = [], [], [], []
    overflow_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or c["mention"] \
                    or c["historical"]:
                continue
            shared = a["obj_tokens"] & c["obj_tokens"]
            shared_spec = sorted(t for t in shared
                                 if t in spec_id)
            shared_th = sorted(set(a["th_emit"])
                               & set(c["th_emit"]))
            if shared_spec or shared_th:
                strong.append((ai, ci, shared_spec, shared_th))
                continue
            shared_gen = sorted(t for t in shared
                                if t in gen_id)
            if shared_gen:
                weak_generic.append((ai, ci, shared_gen))
                continue
            shared_rare = sorted(t for t in shared
                                 if t in rare_id)
            if shared_rare:
                rare_pairs.append((ai, ci, shared_rare))
                continue
            if a["obj_tokens"] and c["obj_tokens"]:
                continue
            shared_surf = sorted(
                t for t in a["surface_tokens"]
                & c["surface_tokens"] if t in surf_id)
            if shared_surf:
                weak_surface.append((ai, ci, shared_surf))
                continue
            shared_over = sorted(
                t for t in a["surface_tokens"]
                & c["surface_tokens"]
                if sdf.get(t, 0) > SURFACE_DF_MAX)
            if shared_over:
                overflow_pairs.append((ai, ci, shared_over))
    df = analysis["df"]
    boundary = dict(
        strong=boundary_dependent(
            [ss for _a, _c, ss, st in strong if ss and not st],
            df, (2, SPECIFIC_DF_MAX)),
        weak_generic=boundary_dependent(
            [ts for _a, _c, ts in weak_generic],
            df, (SPECIFIC_DF_MAX + 1,)),
        weak_surface=boundary_dependent(
            [ts for _a, _c, ts in weak_surface],
            sdf, (2, SURFACE_DF_MAX)))
    (signal_pairs, adjudicated_pairs, subset_pairs,
     residual_pairs) = overflow_partition(
        overflow_pairs, sdf, amb, clauses)
    return dict(strong=strong,
                weak_generic_pairs=weak_generic,
                weak_surface_pairs=weak_surface,
                rare_pairs=rare_pairs,
                weak_generic=len(weak_generic),
                weak_surface=len(weak_surface),
                rare=len(rare_pairs),
                surface_overflow=len(overflow_pairs),
                overflow_pairs=overflow_pairs,
                overflow_signal_pairs=signal_pairs,
                overflow_adjudicated_pairs=adjudicated_pairs,
                overflow_subset_pairs=subset_pairs,
                overflow_residual_pairs=residual_pairs,
                boundary=boundary)

def shares_no_token(a, b):
    """Compiler22: the two rows share no surface token, no
    backtick object token and no thEmit diagnostic code.
    Such a pair is in no token channel whatever the df
    values do, so proximity tiers over share-nothing pairs
    are df-independent given clause extraction."""
    return (not (a["surface_tokens"] & b["surface_tokens"])
            and not (a["obj_tokens"] & b["obj_tokens"])
            and not (set(a["th_emit"]) & set(b["th_emit"])))


def outside_same_line_analysis(clauses, amb, analysis,
                               amb_analysis):
    """Compiler22 partition of the whole opposite-modality
    pair universes, and enumeration of the first tier
    outside candidate generation: share-nothing pairs on
    the same spec line (main must x mustNot; ambiguous
    segment x opposite-modality clause; mention/historical
    excluded as in the existing channels).

    Partition order per pair: existing enumerated channel,
    thEmit-sharing, gated shared backtick token, gated
    shared surface token, share-nothing same line (the
    compiler22 slice), share-nothing same section only,
    share-nothing different section.  The categories are
    disjoint and exhaustive over each universe by
    construction; counting them is bookkeeping, not a
    verdict on any pair.  Lean enumeration of the slice is
    NOT done: SClause/AClause carry only df-banded token
    masks, not the full token sets shares_no_token needs.
    """
    def live(c):
        return not c["mention"] and not c["historical"]

    def category(x, y, in_channel):
        if in_channel:
            return "channel"
        if set(x["th_emit"]) & set(y["th_emit"]):
            return "th_emit"
        if x["obj_tokens"] & y["obj_tokens"]:
            return "gated_shared_obj"
        if x["surface_tokens"] & y["surface_tokens"]:
            return "gated_shared_surface"
        if x["line"] == y["line"]:
            return "nothing_same_line"
        if x["sec_idx"] is not None \
                and x["sec_idx"] == y["sec_idx"]:
            return "nothing_same_section"
        return "nothing_diff_section"

    main_channel = set()
    for rows in (analysis["pairs"],
                 analysis["generic_pairs"],
                 analysis["surface_pairs"],
                 analysis["overflow_pairs"]):
        main_channel |= {(a, b) for a, b, _t in rows}
    main_partition = {}
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            cat = category(clauses[a], clauses[b],
                           (a, b) in main_channel)
            main_partition[cat] = \
                main_partition.get(cat, 0) + 1
            if cat == "nothing_same_line":
                main_pairs.append((a, b))
    amb_channel = set()
    for rows in (amb_analysis["strong"],
                 amb_analysis["weak_generic_pairs"],
                 amb_analysis["rare_pairs"],
                 amb_analysis["weak_surface_pairs"],
                 amb_analysis["overflow_pairs"]):
        amb_channel |= {(a, b) for a, b, *_t in rows}
    amb_partition = {}
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c):
                continue
            cat = category(a, c, (ai, ci) in amb_channel)
            amb_partition[cat] = \
                amb_partition.get(cat, 0) + 1
            if cat == "nothing_same_line":
                amb_pairs.append((ai, ci))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs,
                main_partition=main_partition,
                amb_partition=amb_partition,
                main_universe=len(musts) * len(mustnots),
                amb_universe=sum(amb_partition.values()))


def gated_surface_analysis(clauses, amb, analysis):
    """Compiler23 slice of the gated shared-surface
    category: pairs the surface / weak-surface channels
    drop only on the token-less gate.  Both sides carry a
    backtick object token, no backtick token and no thEmit
    code is shared, and a df 2..5 surface token (the
    surface dictionary) is shared.  Main pairs are
    code-less must x mustNot, as the main surface channel
    requires; ambiguous pairs are non-historical segment x
    live opposite-modality clause, as the weak-surface
    channel requires (its clause side may be coded).
    Disjoint from every existing channel by construction
    (shared backtick/thEmit pairs are in the backtick
    channels, token-less-side pairs in the surface
    channels).  The rest of the gated shared-surface
    category stays UNADJUDICATED.  Membership is
    df-boundary dependent like the surface channel: a
    shared token crossing df 5 -> 6 leaves the slice."""
    surface = set(analysis["surface"])
    main_pairs = []
    musts = [i for i in analysis["eligible"]
             if clauses[i]["modality"] == "must"]
    mustnots = [i for i in analysis["eligible"]
                if clauses[i]["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (x["obj_tokens"] and y["obj_tokens"]):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            shared = sorted(
                t for t in x["surface_tokens"]
                & y["surface_tokens"] if t in surface)
            if shared:
                main_pairs.append((a, b, shared))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or c["mention"] \
                    or c["historical"] \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = sorted(
                t for t in a["surface_tokens"]
                & c["surface_tokens"] if t in surface)
            if shared:
                amb_pairs.append((ai, ci, shared))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_obj_analysis(clauses, amb, amb_channel):
    """Compiler24 slice: the gated shared-backtick
    category of the compiler22 outside partition (main
    841 / ambiguous 0), enumerated in Lean as
    gatedObjCandidatePairs and adjudicated in
    reports/compiler24-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a backtick object
    token, sharing no thEmit code, with at least one
    coded side (thEmit or thMention non-empty).  On the
    real clause table that is exactly the partition
    category gated_shared_obj: a both-code-less pair
    sharing a backtick token lands in the specific /
    generic channels (shared token eligible df >= 2),
    the surface / overflow channels require no shared
    backtick token, and thEmit-sharing pairs are the
    separate th_emit category, which takes precedence
    in the partition.  The test cross-checks this
    equivalence against outside_same_line_analysis
    pair-for-pair.  Membership uses no df threshold:
    specific/generic/rare partition every backtick
    token, so df movement cannot drop a pair from the
    slice (it only moves the shared token between
    dictionaries; the Lean predicate checks all three).

    Ambiguous pairs are computed the same way against
    the existing ambiguous channels (amb_channel: the
    set of (segment, clause) pairs already enumerated
    there): opposite modality, shared backtick token,
    no shared thEmit code, not in a channel.  The
    result is empty on the real table by construction
    (strong / weak-generic / rare partition every
    shared backtick token), not hard-coded empty; the
    synthetic controls in the compiler24 test show the
    definition fires when a pair is outside the
    channels.  The rest of the outside partition stays
    UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)):
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = sorted(x["obj_tokens"]
                            & y["obj_tokens"])
            if shared:
                main_pairs.append((a, b, shared))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c):
                continue
            if (ai, ci) in amb_channel:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = sorted(a["obj_tokens"]
                            & c["obj_tokens"])
            if shared:
                amb_pairs.append((ai, ci, shared))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_coded_surface_analysis(clauses, amb, analysis,
                                 amb_covered):
    """Compiler26 slice: the df 2..5 tier of the gated
    shared-surface residual (main 627 / ambiguous 0),
    enumerated in Lean as
    gatedCodedSurfaceCandidatePairs and adjudicated in
    reports/compiler26-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 2..5 surface
    token (the surface dictionary), sharing no backtick
    object token and no thEmit code, with at least one
    coded side (thEmit or thMention non-empty).  That is
    exactly the part of the gated shared-surface
    category sharing a df 2..5 token: a both-code-less
    pair sharing one is in the surface channel
    (token-less side) or the compiler23 gated-surface
    slice (both sides backticked), a pair sharing a
    backtick token is in a backtick channel or the
    compiler24 gated-obj category, and thEmit-sharing
    pairs are the separate th_emit category.  The test
    cross-checks the partition arithmetic against
    outside_same_line_analysis and that the remaining
    gated residual shares no df 2..5 dictionary token
    (its shared tokens are df > 5 and/or eligible-df
    0..1, i.e. tokens occurring only in coded clauses
    or one code-less clause).
    Membership is df-boundary dependent like the surface
    channel: a shared token crossing df 5 -> 6 moves
    the pair into that residual.

    Ambiguous pairs are computed against amb_covered
    (the existing ambiguous channels plus the compiler23
    amb gated-surface slice): opposite modality, shared
    df 2..5 surface token, no shared backtick token or
    thEmit code, not covered.  The result is empty on
    the real table by construction (token-less side:
    weak-surface channel; both sides backticked:
    compiler23 slice; the clause side's coding does not
    gate either), not hard-coded empty; the synthetic
    controls in the compiler26 test show the definition
    fires when a pair is outside the covered sets.  The
    rest of the outside partition stays
    UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = sorted(
                t for t in x["surface_tokens"]
                & y["surface_tokens"] if t in surface)
            if shared:
                main_pairs.append((a, b, shared))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c):
                continue
            if (ai, ci) in amb_covered:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = sorted(
                t for t in a["surface_tokens"]
                & c["surface_tokens"] if t in surface)
            if shared:
                amb_pairs.append((ai, ci, shared))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band_surface_analysis(clauses, amb, analysis):
    """Compiler27 slice: the df 6..8 band tier of the
    gated shared-surface residual left by compiler26
    (main 552 / ambiguous 86), enumerated in Lean as
    gatedBandSurfaceCandidatePairs /
    ambGatedBandSurfaceCandidatePairs and adjudicated
    in reports/compiler27-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 6..8 surface
    token (the round-11 band dictionary,
    analysis["surface_band_tokens"]), sharing no
    df 2..5 surface token, no backtick object token
    and no thEmit code, with at least one coded side
    (thEmit or thMention non-empty) or both sides
    backticked.  That gate is exactly what drops them
    from candidate generation: a both-code-less pair
    with a token-less side sharing only df > 5 tokens
    is in the overflow channel, a pair sharing a
    df 2..5 token is in the surface channel, the
    compiler23 slice or the compiler26 slice, a pair
    sharing a backtick token is in a backtick channel
    or the compiler24 gated-obj category, and
    thEmit-sharing pairs are the separate th_emit
    category.  So the slice is exactly the part of
    the compiler26 gated residual sharing a df 6..8
    token; the test cross-checks that equivalence
    pair-for-pair against the partition.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 6..8 token and no df 2..5 token,
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.

    Membership is df-boundary dependent at both band
    edges (df 5 -> 6 enters, df 8 -> 9 leaves for the
    remaining residual).  The rest of the outside
    partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)
                    or (x["obj_tokens"]
                        and y["obj_tokens"])):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & surface:
                continue
            shared_band = sorted(shared & band)
            if shared_band:
                main_pairs.append((a, b, shared_band))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & surface:
                continue
            shared_band = sorted(shared & band)
            if shared_band:
                amb_pairs.append((ai, ci, shared_band))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band2_surface_analysis(clauses, amb, analysis):
    """Compiler28 slice: the df 9..11 band tier of the
    gated shared-surface residual left by compiler27
    (main 552 / ambiguous 91), enumerated in Lean as
    gatedBand2SurfaceCandidatePairs /
    ambGatedBand2SurfaceCandidatePairs and adjudicated
    in reports/compiler28-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 9..11 surface
    token (analysis["surface_band2_tokens"]), sharing
    no df 2..8 surface token, no backtick object token
    and no thEmit code, with at least one coded side
    (thEmit or thMention non-empty) or both sides
    backticked.  That gate is exactly what drops them
    from candidate generation: a both-code-less pair
    with a token-less side sharing only df > 5 tokens
    is in the overflow channel, a pair sharing a
    df 2..5 token is in the surface channel, the
    compiler23 slice or the compiler26 slice, a pair
    sharing a df 6..8 token (and no df 2..5 token) is
    in the compiler27 slice, a pair sharing a backtick
    token is in a backtick channel or the compiler24
    gated-obj category, and thEmit-sharing pairs are
    the separate th_emit category.  So the slice is
    exactly the part of the compiler27 gated residual
    sharing a df 9..11 token; the test cross-checks
    that equivalence pair-for-pair against the
    partition.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 9..11 token and no df 2..8 token,
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.

    Membership is df-boundary dependent at both band
    edges (df 8 -> 9 enters, df 11 -> 12 leaves for
    the remaining residual).  The rest of the outside
    partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)
                    or (x["obj_tokens"]
                        and y["obj_tokens"])):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & surface or shared & band:
                continue
            shared_band2 = sorted(shared & band2)
            if shared_band2:
                main_pairs.append((a, b, shared_band2))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & surface or shared & band:
                continue
            shared_band2 = sorted(shared & band2)
            if shared_band2:
                amb_pairs.append((ai, ci, shared_band2))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)



def gated_band3_surface_analysis(clauses, amb, analysis):
    """Compiler29 slice: the df 12..16 band tier of the
    gated shared-surface residual left by compiler28
    (main 505 / ambiguous 67), enumerated in Lean as
    gatedBand3SurfaceCandidatePairs /
    ambGatedBand3SurfaceCandidatePairs and adjudicated
    in reports/compiler29-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 12..16 surface
    token (analysis["surface_band3_tokens"]), sharing
    no df 2..11 surface token, no backtick object token
    and no thEmit code, with at least one coded side
    (thEmit or thMention non-empty) or both sides
    backticked.  That gate is exactly what drops them
    from candidate generation: a both-code-less pair
    with a token-less side sharing only df > 5 tokens
    is in the overflow channel, a pair sharing a
    df 2..5 token is in the surface channel, the
    compiler23 slice or the compiler26 slice, a pair
    sharing a df 6..8 token (and no df 2..5 token) is
    in the compiler27 slice, a pair sharing a backtick
    token is in a backtick channel or the compiler24
    gated-obj category, and thEmit-sharing pairs are
    the separate th_emit category.  So the slice is
    exactly the part of the compiler28 gated residual
    sharing a df 12..16 token; the test cross-checks
    that equivalence pair-for-pair against the
    partition.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 12..16 token and no df 2..11 token,
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.

    Membership is df-boundary dependent at both band
    edges (df 11 -> 12 enters, df 16 -> 17 leaves for
    the remaining residual).  The rest of the outside
    partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)
                    or (x["obj_tokens"]
                        and y["obj_tokens"])):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2:
                continue
            shared_band3 = sorted(shared & band3)
            if shared_band3:
                main_pairs.append((a, b, shared_band3))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2:
                continue
            shared_band3 = sorted(shared & band3)
            if shared_band3:
                amb_pairs.append((ai, ci, shared_band3))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band4_surface_analysis(clauses, amb, analysis):
    """Compiler30 slice: the df 17..18 band tier of the
    gated shared-surface residual left by compiler29
    (main 577 / ambiguous 67), enumerated in Lean as
    gatedBand4SurfaceCandidatePairs /
    ambGatedBand4SurfaceCandidatePairs and adjudicated
    in reports/compiler30-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 17..18 surface
    token (analysis["surface_band4_tokens"]), sharing
    no df 2..16 surface token, no backtick object token
    and no thEmit code, with at least one coded side
    (thEmit or thMention non-empty) or both sides
    backticked.  That gate is exactly what drops them
    from candidate generation: a both-code-less pair
    with a token-less side sharing only df > 5 tokens
    is in the overflow channel, a pair sharing a
    df 2..5 token is in the surface channel, the
    compiler23 slice or the compiler26 slice, a pair
    sharing a df 6..8 token (and no df 2..5 token) is
    in the compiler27 slice, a pair sharing a df 9..11
    token (and no df 2..8 token) is in the compiler28
    slice, a pair sharing a df 12..16 token (and no
    df 2..11 token) is in the compiler29 slice, a pair
    sharing a backtick token is in a backtick channel
    or the compiler24 gated-obj category, and
    thEmit-sharing pairs are the separate th_emit
    category.  So the slice is exactly the part of the
    compiler29 gated residual sharing a df 17..18
    token; the test cross-checks that equivalence
    pair-for-pair against the partition.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 17..18 token and no df 2..16 token,
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.

    Membership is df-boundary dependent at both band
    edges (df 16 -> 17 enters, df 18 -> 19 leaves for
    the remaining residual).  The rest of the outside
    partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)
                    or (x["obj_tokens"]
                        and y["obj_tokens"])):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2 or shared & band3:
                continue
            shared_band4 = sorted(shared & band4)
            if shared_band4:
                main_pairs.append((a, b, shared_band4))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2 or shared & band3:
                continue
            shared_band4 = sorted(shared & band4)
            if shared_band4:
                amb_pairs.append((ai, ci, shared_band4))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band5_surface_analysis(clauses, amb, analysis):
    """Compiler31 slice: the df 19..38 band tier of the
    gated shared-surface residual left by compiler30
    (main 432 / ambiguous 17), enumerated in Lean as
    gatedBand5SurfaceCandidatePairs /
    ambGatedBand5SurfaceCandidatePairs and adjudicated
    in reports/compiler31-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 19..38 surface
    token (analysis["surface_band5_tokens"]), sharing
    no df 2..18 surface token, no backtick object token
    and no thEmit code, with at least one coded side
    (thEmit or thMention non-empty) or both sides
    backticked.  That gate is exactly what drops them
    from candidate generation: a both-code-less pair
    with a token-less side sharing only df > 5 tokens
    is in the overflow channel, a pair sharing a
    df 2..5 token is in the surface channel, the
    compiler23 slice or the compiler26 slice, a pair
    sharing a df 6..8 token (and no df 2..5 token) is
    in the compiler27 slice, a pair sharing a df 9..11
    token (and no df 2..8 token) is in the compiler28
    slice, a pair sharing a df 12..16 token (and no
    df 2..11 token) is in the compiler29 slice, a pair
    sharing a df 17..18 token (and no df 2..16 token)
    is in the compiler30 slice, a pair sharing a
    backtick token is in a backtick channel or the
    compiler24 gated-obj category, and thEmit-sharing
    pairs are the separate th_emit category.  So the
    slice is exactly the part of the compiler30 gated
    residual sharing a df 19..38 token; the test
    cross-checks that equivalence pair-for-pair against
    the partition.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 19..38 token and no df 2..18 token,
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.

    Membership is df-boundary dependent at both band
    edges (df 18 -> 19 enters, df 38 -> 39 leaves for
    the remaining residual).  The rest of the outside
    partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (coded(x) or coded(y)
                    or (x["obj_tokens"]
                        and y["obj_tokens"])):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2 or shared & band3 \
                    or shared & band4:
                continue
            shared_band5 = sorted(shared & band5)
            if shared_band5:
                main_pairs.append((a, b, shared_band5))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & surface or shared & band \
                    or shared & band2 or shared & band3 \
                    or shared & band4:
                continue
            shared_band5 = sorted(shared & band5)
            if shared_band5:
                amb_pairs.append((ai, ci, shared_band5))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band6_surface_analysis(clauses, amb, analysis):
    """Compiler32 slice: the both-backticked sub-tier
    of the df 39..54 band tier of the gated
    shared-surface residual left by compiler31
    (main 403 / ambiguous 303), enumerated in Lean as
    gatedBand6SurfaceCandidatePairs /
    ambGatedBand6SurfaceCandidatePairs and adjudicated
    in reports/compiler32-k08.md.  On the current spec
    the df 39..54 band dictionary
    (analysis["surface_band6_tokens"]) is the single
    token K:グリフ (df 54); J:場合 (df 68) is the only
    dictionary token above 54.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 39..54 surface
    token, sharing no df 2..38 surface token, no
    backtick object token and no thEmit code, with
    BOTH sides backticked.  That gate is the
    compiler23 token-less-gate split applied to this
    band: a both-code-less pair with a token-less
    side sharing only df > 5 tokens is in the
    overflow channel, a coded pair with a token-less
    side sharing a df 39..54 token (main 335) stays
    in the gated residual for a later slice, a pair
    sharing a df 2..38 token is in a surface channel
    or an earlier gated slice, a pair sharing a
    backtick token is in a backtick channel or the
    compiler24 gated-obj category, and thEmit-sharing
    pairs are the separate th_emit category.  So the
    slice is exactly the both-backticked part of the
    compiler31 gated residual sharing a df 39..54
    token; the test cross-checks that equivalence
    pair-for-pair against the partition, and the
    split arithmetic df 39..54 band main 738 =
    slice 403 + token-less-side remainder 335,
    ambiguous 303 = slice 303 + remainder 0.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df 39..54 token and no df 2..38 token,
    backtick token or thEmit code.  As in the earlier
    band tiers the token-less remainder is the
    ambiguous overflow channel whatever the clause
    side's coding, so on the current spec the
    ambiguous slice is the whole ambiguous
    df 39..54 band tier.

    Membership is df-boundary dependent at both band
    edges (df 38 -> 39 enters, df 54 -> 55 leaves
    for the remaining residual).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    lower = surface | band | band2 | band3 | band4 | band5
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (x["obj_tokens"] and y["obj_tokens"]):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band6 = sorted(shared & band6)
            if shared_band6:
                main_pairs.append((a, b, shared_band6))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & lower:
                continue
            shared_band6 = sorted(shared & band6)
            if shared_band6:
                amb_pairs.append((ai, ci, shared_band6))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band6_tokenless_surface_analysis(
        clauses, amb, analysis):
    """Compiler33 slice: the token-less-side remainder
    of the df 39..54 band tier of the gated
    shared-surface residual left by compiler32
    (main 335 / ambiguous 0), enumerated in Lean as
    gatedBand6TokenlessSurfaceCandidatePairs (main
    only) and adjudicated in
    reports/compiler33-k08.md.  On the current spec
    the df 39..54 band dictionary
    (analysis["surface_band6_tokens"]) is the single
    token K:グリフ (df 54); J:場合 (df 68) is the only
    dictionary token above 54.  Together with the
    compiler32 both-backticked sub-tier this
    completes the band tier (main 738 = 403 + 335,
    ambiguous 303 = 303 + 0).

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df 39..54 surface
    token, sharing no df 2..38 surface token, no
    backtick object token and no thEmit code, with
    at least one token-less side and at least one
    coded side (thEmit or thMention non-empty).
    That gate is exactly what drops them from
    candidate generation: a both-code-less pair with
    a token-less side sharing only df > 5 tokens is
    in the overflow channel (adjudicated there by
    the adjword signal), a both-backticked pair
    sharing a df 39..54 token is the compiler32
    slice, a pair sharing a df 2..38 token is in a
    surface channel or an earlier gated slice, a
    pair sharing a backtick token is in a backtick
    channel or the compiler24 gated-obj category,
    and thEmit-sharing pairs are the separate
    th_emit category.  So the slice is exactly the
    token-less-side part of the compiler32 gated
    residual sharing a df 39..54 token; the test
    cross-checks that equivalence pair-for-pair
    against the partition.

    There is no ambiguous list: an ambiguous pair
    with a token-less side is in the ambiguous
    overflow channel whatever the clause side's
    coding (that channel has no coded-side gate),
    so the ambiguous df 39..54 band tier was already
    exhausted by the compiler32 both-backticked
    sub-tier.  The amb argument is accepted for
    signature symmetry with the other band tiers and
    the returned amb_pairs is always empty.

    Membership is df-boundary dependent at both band
    edges (df 38 -> 39 enters, df 54 -> 55 leaves
    for the remaining residual, which then shares no
    df 2..54 dictionary token).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    lower = surface | band | band2 | band3 | band4 | band5
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if x["obj_tokens"] and y["obj_tokens"]:
                continue
            if not (coded(x) or coded(y)):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band6 = sorted(shared & band6)
            if shared_band6:
                main_pairs.append((a, b, shared_band6))
    return dict(main_pairs=main_pairs, amb_pairs=[])


def gated_band7_surface_analysis(clauses, amb, analysis):
    """Compiler34 slice: the both-backticked sub-tier
    of the df > 54 band tier of the gated
    shared-surface residual left by compiler33
    (main 508 / ambiguous 275), enumerated in Lean as
    gatedBand7SurfaceCandidatePairs /
    ambGatedBand7SurfaceCandidatePairs and adjudicated
    in reports/compiler34-k08.md.  On the current spec
    the df > 54 band dictionary
    (analysis["surface_band7_tokens"]) is the single
    token J:場合 (df 68); K:グリフ (df 54) is the
    highest dictionary token at or below 54.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df > 54 surface
    token, sharing no df 2..54 surface token, no
    backtick object token and no thEmit code, with
    BOTH sides backticked.  That gate is the
    compiler23/32 token-less-gate split applied to
    this band: a both-code-less pair with a
    token-less side sharing only df > 5 tokens is in
    the overflow channel, a coded pair with a
    token-less side sharing a df > 54 token (main
    1554) stays in the gated residual for a later
    slice, a pair sharing a df 2..54 token is in a
    surface channel or an earlier gated slice, a pair
    sharing a backtick token is in a backtick channel
    or the compiler24 gated-obj category, and
    thEmit-sharing pairs are the separate th_emit
    category.  So the slice is exactly the
    both-backticked part of the compiler33 gated
    residual sharing a df > 54 token; the test
    cross-checks that equivalence pair-for-pair
    against the partition, and the split arithmetic
    df > 54 band main 2062 = slice 508 + token-less-
    side remainder 1554, ambiguous 275 = slice 275 +
    remainder 0.

    Ambiguous pairs are non-historical segment x live
    opposite-modality clause, both sides backticked,
    sharing a df > 54 token and no df 2..54 token,
    backtick token or thEmit code.  As in the earlier
    band tiers the token-less remainder is the
    ambiguous overflow channel whatever the clause
    side's coding, so on the current spec the
    ambiguous slice is the whole ambiguous df > 54
    band tier.

    Membership is df-boundary dependent at the lower
    band edge only (df 54 -> 55 enters from the
    df 39..54 tier; no upper edge).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    band7 = set(analysis["surface_band7_tokens"])
    lower = surface | band | band2 | band3 | band4 \
        | band5 | band6
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not (x["obj_tokens"] and y["obj_tokens"]):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band7 = sorted(shared & band7)
            if shared_band7:
                main_pairs.append((a, b, shared_band7))
    amb_pairs = []
    for ai, a in enumerate(amb):
        if a["historical"] or not a["obj_tokens"]:
            continue
        opp = AMB_OPPOSITE[a["amb_name"]]
        for ci, c in enumerate(clauses):
            if c["modality"] != opp or not live(c) \
                    or not c["obj_tokens"]:
                continue
            if a["obj_tokens"] & c["obj_tokens"]:
                continue
            if set(a["th_emit"]) & set(c["th_emit"]):
                continue
            shared = a["surface_tokens"] \
                & c["surface_tokens"]
            if shared & lower:
                continue
            shared_band7 = sorted(shared & band7)
            if shared_band7:
                amb_pairs.append((ai, ci, shared_band7))
    return dict(main_pairs=main_pairs, amb_pairs=amb_pairs)


def gated_band7_must_tokenless_surface_analysis(
        clauses, amb, analysis):
    """Compiler35 slice: the must-side token-less
    sub-tier of the token-less-side remainder of the
    df > 54 band tier of the gated shared-surface
    residual left by compiler34 (main 539 /
    ambiguous 0), enumerated in Lean as
    gatedBand7MustTokenlessSurfaceCandidatePairs
    (main only) and adjudicated in
    reports/compiler35-k08.md.  On the current spec
    the df > 54 band dictionary
    (analysis["surface_band7_tokens"]) is the single
    token J:場合 (df 68); K:グリフ (df 54) is the
    highest dictionary token at or below 54.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df > 54 surface
    token, sharing no df 2..54 surface token, no
    backtick object token and no thEmit code, with
    the MUST side token-less (the mustNot side
    backticked or token-less) and at least one coded
    side (thEmit or thMention non-empty).  That gate
    is exactly what drops them from candidate
    generation: a both-code-less pair with a
    token-less side sharing only df > 5 tokens is in
    the overflow channel, a both-backticked pair
    sharing a df > 54 token is the compiler34 slice,
    a must-backticked / mustNot-token-less coded
    pair sharing a df > 54 token (main 1015) stays
    in the gated residual for a later slice, a pair
    sharing a df 2..54 token is in a surface channel
    or an earlier gated slice, a pair sharing a
    backtick token is in a backtick channel or the
    compiler24 gated-obj category, and thEmit-sharing
    pairs are the separate th_emit category.  So the
    slice is exactly the must-side token-less part of
    the compiler34 gated residual sharing a df > 54
    token; the test cross-checks that equivalence
    pair-for-pair against the partition, and the
    split arithmetic token-less-side case remainder
    main 1554 = slice 539 + must-backticked /
    mustNot-token-less remainder 1015, ambiguous
    0 = 0 + 0.

    There is no ambiguous list: an ambiguous pair
    with a token-less side is in the ambiguous
    overflow channel whatever the clause side's
    coding (that channel has no coded-side gate),
    and on the current spec every ambiguous
    case-word pair was already both-backticked, so
    the ambiguous df > 54 band tier was exhausted by
    the compiler34 sub-tier.  The amb argument is
    accepted for signature symmetry with the other
    band tiers and the returned amb_pairs is always
    empty.

    Membership is df-boundary dependent at the lower
    band edge only (df 54 -> 55 enters from the
    df 39..54 tier; no upper edge).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    band7 = set(analysis["surface_band7_tokens"])
    lower = surface | band | band2 | band3 | band4 \
        | band5 | band6
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if x["obj_tokens"]:
                continue
            if not (coded(x) or coded(y)):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band7 = sorted(shared & band7)
            if shared_band7:
                main_pairs.append((a, b, shared_band7))
    return dict(main_pairs=main_pairs, amb_pairs=[])


def gated_band7_must_coded_only_surface_analysis(
        clauses, amb, analysis):
    """Compiler36 slice: the coded-must-only sub-tier
    of the must-backticked / mustNot-token-less
    remainder of the df > 54 band tier of the gated
    shared-surface residual left by compiler35
    (main 475 / ambiguous 0), enumerated in Lean as
    gatedBand7MustCodedOnlySurfaceCandidatePairs
    (main only) and adjudicated in
    reports/compiler36-k08.md.  On the current spec
    the df > 54 band dictionary
    (analysis["surface_band7_tokens"]) is the single
    token J:場合 (df 68); K:グリフ (df 54) is the
    highest dictionary token at or below 54.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df > 54 surface
    token, sharing no df 2..54 surface token, no
    backtick object token and no thEmit code, with
    the MUST side backticked and coded (thEmit or
    thMention non-empty) and the mustNot side
    token-less and code-less.  That gate is exactly
    what drops them from candidate generation: a
    both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a both-backticked pair sharing a
    df > 54 token is the compiler34 slice, a
    must-side token-less coded pair sharing a
    df > 54 token is the compiler35 slice, a
    mustNot-coded must-backticked /
    mustNot-token-less pair sharing a df > 54 token
    (main 540) stays in the gated residual for a
    later slice, a pair sharing a df 2..54 token is
    in a surface channel or an earlier gated slice,
    a pair sharing a backtick token is in a backtick
    channel or the compiler24 gated-obj category,
    and thEmit-sharing pairs are the separate
    th_emit category.  So the slice is exactly the
    coded-must-only part of the compiler35 gated
    residual sharing a df > 54 token; the test
    cross-checks that equivalence pair-for-pair
    against the partition, and the split arithmetic
    must-backticked / mustNot-token-less case
    remainder main 1015 = slice 475 + mustNot-coded
    remainder 540, ambiguous 0 = 0 + 0.

    There is no ambiguous list: an ambiguous pair
    with a token-less side is in the ambiguous
    overflow channel whatever the clause side's
    coding (that channel has no coded-side gate),
    and on the current spec every ambiguous
    case-word pair was already both-backticked, so
    the ambiguous df > 54 band tier was exhausted by
    the compiler34 sub-tier.  The amb argument is
    accepted for signature symmetry with the other
    band tiers and the returned amb_pairs is always
    empty.

    Membership is df-boundary dependent at the lower
    band edge only (df 54 -> 55 enters from the
    df 39..54 tier; no upper edge).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    band7 = set(analysis["surface_band7_tokens"])
    lower = surface | band | band2 | band3 | band4 \
        | band5 | band6
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not x["obj_tokens"] or y["obj_tokens"]:
                continue
            if not coded(x) or coded(y):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band7 = sorted(shared & band7)
            if shared_band7:
                main_pairs.append((a, b, shared_band7))
    return dict(main_pairs=main_pairs, amb_pairs=[])


def gated_band7_mustnot_coded_surface_analysis(
        clauses, amb, analysis):
    """Compiler37 slice: the mustNot-coded remainder of
    the must-backticked / mustNot-token-less remainder
    of the df > 54 band tier of the gated
    shared-surface residual left by compiler36
    (main 540 / ambiguous 0), enumerated in Lean as
    gatedBand7MustNotCodedSurfaceCandidatePairs
    (main only) and adjudicated in
    reports/compiler37-k08.md.  On the current spec
    the df > 54 band dictionary
    (analysis["surface_band7_tokens"]) is the single
    token J:場合 (df 68); K:グリフ (df 54) is the
    highest dictionary token at or below 54.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a df > 54 surface
    token, sharing no df 2..54 surface token, no
    backtick object token and no thEmit code, with
    the MUST side backticked and the mustNot side
    token-less and coded (thEmit or thMention
    non-empty; the must side may be coded or
    code-less).  That gate is exactly what drops
    them from candidate generation: a both-code-less
    pair with a token-less side sharing only df > 5
    tokens is in the overflow channel, a
    both-backticked pair sharing a df > 54 token is
    the compiler34 slice, a must-side token-less
    coded pair sharing a df > 54 token is the
    compiler35 slice, a coded-must-only
    must-backticked / mustNot-token-less pair
    sharing a df > 54 token is the compiler36 slice,
    a pair sharing a df 2..54 token is in a surface
    channel or an earlier gated slice, a pair sharing
    a backtick token is in a backtick channel or the
    compiler24 gated-obj category, and thEmit-sharing
    pairs are the separate th_emit category.  So the
    slice is exactly the mustNot-coded part of the
    compiler36 gated residual sharing a df > 54
    token; the test cross-checks that equivalence
    pair-for-pair against the partition, and the
    split arithmetic must-backticked /
    mustNot-token-less case remainder main 1015 =
    compiler36 475 + slice 540, ambiguous 0 = 0 + 0,
    completing the df > 54 band tier at main 2062 =
    compiler34 508 + compiler35 539 + compiler36 475
    + slice 540, ambiguous 275 = 275 + 0 + 0 + 0.

    There is no ambiguous list: an ambiguous pair
    with a token-less side is in the ambiguous
    overflow channel whatever the clause side's
    coding (that channel has no coded-side gate),
    and on the current spec every ambiguous
    case-word pair was already both-backticked, so
    the ambiguous df > 54 band tier was exhausted by
    the compiler34 sub-tier.  The amb argument is
    accepted for signature symmetry with the other
    band tiers and the returned amb_pairs is always
    empty.

    Membership is df-boundary dependent at the lower
    band edge only (df 54 -> 55 enters from the
    df 39..54 tier; no upper edge).  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def coded(c):
        return bool(c["th_emit"] or c["th_mention"])

    surface = set(analysis["surface"])
    band = set(analysis["surface_band_tokens"])
    band2 = set(analysis["surface_band2_tokens"])
    band3 = set(analysis["surface_band3_tokens"])
    band4 = set(analysis["surface_band4_tokens"])
    band5 = set(analysis["surface_band5_tokens"])
    band6 = set(analysis["surface_band6_tokens"])
    band7 = set(analysis["surface_band7_tokens"])
    lower = surface | band | band2 | band3 | band4 \
        | band5 | band6
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not x["obj_tokens"] or y["obj_tokens"]:
                continue
            if not coded(y):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = x["surface_tokens"] \
                & y["surface_tokens"]
            if shared & lower:
                continue
            shared_band7 = sorted(shared & band7)
            if shared_band7:
                main_pairs.append((a, b, shared_band7))
    return dict(main_pairs=main_pairs, amb_pairs=[])


def gated_low_surface_analysis(clauses, amb, analysis):
    """Compiler38 slice: the eligible-df 0..1 layer of
    the gated shared-surface residual left by
    compiler37 (main 721 / ambiguous 99), enumerated in
    Lean as gatedLowSurfaceCandidatePairs /
    ambGatedLowSurfaceCandidatePairs and adjudicated in
    reports/compiler38-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing at least one surface
    token, every shared surface token of eligible df
    0..1 (no df >= 2 surface token), sharing no
    backtick object token and no thEmit code.
    Ambiguous pairs are the same shape between a
    non-historical ambiguous segment and an
    opposite-modality live clause.  That is exactly
    what drops them from candidate generation and from
    every earlier gated slice: a pair sharing a df 2..5
    token is in a surface channel or the compiler23/26
    slices, a pair sharing a df 6..54 or df > 54 token
    is in a gated band slice or an overflow channel, a
    pair sharing a backtick token is in a backtick
    channel or the compiler24 gated-obj category, and
    thEmit-sharing pairs are the separate th_emit
    category.  So the slice is exactly the compiler37
    gated residual; the test cross-checks that
    equivalence pair-for-pair against the partition,
    and the gated category then splits completely:
    main 6833 = compiler23 67 + compiler26 627 +
    compiler27 552 + compiler28 552 + compiler29 505 +
    compiler30 577 + compiler31 432 + compiler32 403 +
    compiler33 335 + compiler34 508 + compiler35 539 +
    compiler36 475 + compiler37 540 + this slice 721,
    ambiguous 1100 = 95 + 0 + 86 + 91 + 67 + 67 + 17 +
    303 + 0 + 275 + 0 + 0 + 0 + this slice 99, residual
    main 0 / ambiguous 0.

    Representation change (bounded): the dictionary
    analysis["gated_low_surface_tokens"] holds only
    the eligible-df 0..1 surface tokens occurring on
    both sides of an opposite-modality pair universe
    (a live must and a live mustNot clause, or a
    non-historical ambiguous segment and an opposite
    live clause), and every clause/ambiguous row is
    annotated with gated_low_surface_token_mask over
    it for the Lean row field.  A token shared by a
    slice pair occurs on both sides by definition, so
    it is in the dictionary; a df 0..1 token occurring
    on one side only can never be shared by such a
    pair and needs no bit.  On the current spec the
    dictionary is 167 tokens, against 1981 eligible-df
    0..1 surface tokens occurring in clauses/segments
    overall, so the mask decide cost stays in the range
    of the existing overflow mask instead of a
    1981-bit mask.  Membership is df-boundary
    dependent at the df 1 -> 2 edge, and the dictionary
    is regenerated from the spec.  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    sdf = analysis["sdf"]
    must_toks = set()
    mustnot_toks = set()
    for c in clauses:
        if live(c) and c["modality"] == "must":
            must_toks |= c["surface_tokens"]
        elif live(c) and c["modality"] == "mustNot":
            mustnot_toks |= c["surface_tokens"]
    amb_toks = set()
    opp_toks = set()
    for a in amb:
        if a["historical"]:
            continue
        amb_toks |= a["surface_tokens"]
        opp = AMB_OPPOSITE[a["amb_name"]]
        for c in clauses:
            if live(c) and c["modality"] == opp:
                opp_toks |= c["surface_tokens"]
    tokens = sorted(
        t for t in (must_toks & mustnot_toks)
        | (amb_toks & opp_toks)
        if sdf.get(t, 0) <= 1)
    tok_id = {t: i for i, t in enumerate(tokens)}
    analysis["gated_low_surface_tokens"] = tokens
    for row in list(clauses) + list(amb):
        row["gated_low_surface_token_mask"] = sum(
            1 << tok_id[t] for t in row["surface_tokens"]
            if t in tok_id)
    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared = sorted(
                t for t in x["surface_tokens"]
                & y["surface_tokens"]
                if sdf.get(t, 0) <= 1)
            if shared and len(shared) == len(
                    x["surface_tokens"]
                    & y["surface_tokens"]):
                main_pairs.append((a, b, shared))
    amb_pairs = []
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if x["obj_tokens"] & y["obj_tokens"]:
                continue
            if set(x["th_emit"]) & set(y["th_emit"]):
                continue
            shared_all = x["surface_tokens"] \
                & y["surface_tokens"]
            shared = sorted(
                t for t in shared_all
                if sdf.get(t, 0) <= 1)
            if shared and len(shared) == len(shared_all):
                amb_pairs.append((ai, ci, shared))
    return dict(main_pairs=main_pairs,
                amb_pairs=amb_pairs, tokens=tokens)


def th_emit_analysis(clauses, amb, amb_channel):
    """Compiler39 slice: the thEmit-sharing category of
    the compiler22 outside partition (main 28 /
    ambiguous 0), enumerated in Lean as
    thEmitCandidatePairs and adjudicated in
    reports/compiler39-k08.md.

    Main pairs are live (non-mention, non-historical)
    must x mustNot pairs sharing a thEmit diagnostic
    code.  Both sides carry a code by construction, so
    no such pair is in a code-less channel, and the
    partition places the category before the gated
    shared-token categories, so this is exactly the
    partition category; the test cross-checks the
    equivalence pair-for-pair.  Ambiguous pairs are
    computed the same way against the existing
    ambiguous channels (amb_channel): opposite modality,
    shared thEmit code, not in a channel.  The result
    is empty on the real table by construction (the
    round-9 strong channel already enumerates every
    ambiguous thEmit-sharing pair, 8 on the current
    spec, returned as amb_sharing_pairs for the split
    arithmetic), not hard-coded empty; the synthetic
    controls in the compiler39 test show the definition
    fires when a pair is outside the channels.
    Membership uses no df threshold.  The rest of the
    outside partition stays UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    main_pairs = []
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            shared = sorted(set(clauses[a]["th_emit"])
                            & set(clauses[b]["th_emit"]))
            if shared:
                main_pairs.append((a, b, shared))
    amb_sharing_pairs = []
    amb_pairs = []
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            shared = sorted(set(x["th_emit"])
                            & set(y["th_emit"]))
            if not shared:
                continue
            amb_sharing_pairs.append((ai, ci, shared))
            if (ai, ci) not in amb_channel:
                amb_pairs.append((ai, ci, shared))
    return dict(main_pairs=main_pairs,
                amb_pairs=amb_pairs,
                amb_sharing_pairs=amb_sharing_pairs)


def marked_amb_analysis(spec_text, clauses):
    """Compiler39 inventory: ambiguous forms inside
    already-marked segments (23 segments / 24 form
    occurrences on the current spec), enumerated in
    Lean as markedAmbSegments and adjudicated in
    reports/compiler39-k08.md against the co-occurring
    marked clause(s) of the same segment.

    A segment is in the inventory iff it carries an
    AMB_MARKERS form and a main marker -- exactly the
    segments extract_ambiguous counts as n_in_marked
    (including any inside 1.2, which the count also
    includes; none on the current spec).  One row per
    segment: priority amb kind as in extract_ambiguous,
    every ambiguous-form occurrence in segment order
    (one current segment carries both できる and
    できない), the merged main markers, and the clause
    indices extract() emitted for the segment, matched
    by (line, segment) occurrence order so duplicate
    segment texts map to successive clause groups.
    The co-occurring main clause(s) already enter the
    pair universes; the ambiguous form is not
    separately paired against opposite-modality clauses
    elsewhere (stated scope limit)."""
    by_key = {}
    for idx, c in enumerate(clauses):
        by_key.setdefault((c["line"], c["segment"]),
                          []).append(idx)
    used = {}
    rows = []
    lines = spec_text.splitlines()
    sections, sec_index = [], {}
    cur_idx, cur_sec = None, None
    in_fence = False
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur_sec = m.group(2)
            if cur_sec not in sec_index:
                sec_index[cur_sec] = len(sections)
                sections.append(cur_sec)
            cur_idx = sec_index[cur_sec]
            continue
        for seg in segments(line):
            forms = []
            for k, (name, pat) in enumerate(AMB_MARKERS):
                for mm in pat.finditer(seg):
                    forms.append((mm.start(), k, name,
                                  mm.group(0)))
            if not forms:
                continue
            merged = merged_markers(seg)
            if not merged:
                continue
            forms.sort()
            kind = next(
                k for k, (_name, pat)
                in enumerate(AMB_MARKERS) if pat.search(seg))
            seg_stripped = seg.strip()
            key = (i, seg_stripped)
            start = used.get(key, 0)
            clause_idxs = by_key.get(key, [])[
                start:start + len(merged)]
            used[key] = start + len(merged)
            if len(clause_idxs) != len(merged) or [
                    clauses[c]["modality"]
                    for c in clause_idxs] != [
                        mod for mod, _kind in merged]:
                raise AssertionError(
                    ("marked segment clause mapping", i,
                     seg_stripped, clause_idxs, merged))
            rows.append(dict(
                idx=len(rows), sec_idx=cur_idx, sec=cur_sec,
                line=i, amb_kind=kind,
                amb_name=AMB_MARKERS[kind][0],
                amb_forms=[(name, text)
                           for _s, _k, name, text in forms],
                markers=merged, clause_idxs=clause_idxs,
                mention=(cur_sec == "1.2"),
                historical=("rc64 では" in seg
                            and "だった" in seg),
                excerpt=seg_stripped[:EXCERPT_CAP],
                segment=seg_stripped))
    return rows


def share_nothing_near_analysis(clauses, amb):
    """Compiler40/41/42/43/44/45/46/47 slices: share-nothing
    pairs in the same section at line distance 1..2
    (main 194 / ambiguous 53 on the current spec,
    compiler40), at line distance 3..6 (main 307 /
    ambiguous 87, compiler41), at line distance 7..20
    (main 318 / ambiguous 79, compiler42), at line
    distance 21..34 (main 320 / ambiguous 86,
    compiler43), at line distance 35..60 (main 334 /
    ambiguous 74, compiler44) and at line distance
    >= 61 (main 253 / ambiguous 12, compiler45,
    exhausting the same-section category) and in
    different sections at line distance 1..20
    (main 386 / ambiguous 74, compiler46), at line
    distance 21..34 (main 363 / ambiguous 86,
    compiler47) and at line distance 35..44
    (main 350 / ambiguous 114, compiler48), plus
    Lean enumeration
    of the
    compiler22 same-line share-nothing tier
    (main 87 / ambiguous 23, adjudicated there).

    A pair is share-nothing iff shares_no_token: no
    shared surface token, backtick object token or
    thEmit code.  Such a pair is in no token channel
    whatever the df values do, so the proximity tiers
    (same line / same section distance 1..2 / same
    section distance >= 3 / different section) split
    the compiler22 nothing_* partition categories
    exactly; generate() asserts the counts against
    outside_same_line_analysis.  Membership uses no df
    threshold.

    Lean enumeration became possible at compiler38:
    specific/generic/rare partition every backtick
    object token, the surface/overflow masks cover
    every eligible-df >= 2 surface token, and the
    gatedLow mask covers every eligible-df 0..1 surface
    token occurring on both sides of an
    opposite-modality pair universe -- and a shared
    token occurs on both sides by definition, so the
    three masks jointly detect every shared surface
    token of a main or ambiguous opposite-modality
    pair.  The compiler40 test verifies the mask
    predicate against shares_no_token over both whole
    pair universes (0 mismatches).  The same-section
    distance >= 61 tier is enumerated at compiler45
    (main 253 / ambiguous 12;
    main_same_section_far keeps the compiler40
    distance >= 3 total, main 1532 / ambiguous 338,
    main_same_section_farther keeps the compiler41
    distance >= 7 total, main 1225 / ambiguous 251,
    main_same_section_beyond20 keeps the compiler42
    distance >= 21 total, main 907 / ambiguous 172,
    and main_same_section_beyond34 keeps the
    compiler43 distance >= 35 total, main 587 /
    ambiguous 86, split here into the distance
    35..60 lists plus the distance >= 61 lists;
    main_same_section_beyond60 /
    amb_same_section_beyond60 keep the compiler44
    distance >= 61 count meaning, now the lengths of
    the far61plus lists).  The different-section
    distance 1..20 tier is enumerated at compiler46
    (main 386 / ambiguous 74; main_diff_section /
    amb_diff_section keep the compiler22
    nothing_diff_section total meaning, main 46086 /
    ambiguous 12741, now split into the diff_near20
    lists plus the diff_section_beyond20 counts,
    main 45700 / ambiguous 12667; a pair with a
    missing section index is not in the diff_near20
    lists and stays in the beyond20 count, and
    distance 0 stays in the same-line tier).  The
    different-section distance 21..34 tier is
    enumerated at compiler47 (main 363 / ambiguous
    86; main_diff_section_beyond20 /
    amb_diff_section_beyond20 keep the compiler46
    distance >= 21 total meaning, main 45700 /
    ambiguous 12667, now split into the diff_2134
    lists plus the diff_section_beyond34 counts,
    main 45337 / ambiguous 12581; a pair with a
    missing section index is not in the diff_2134
    lists and stays in the beyond34 count).  The
    different-section distance 35..44 tier is
    enumerated at compiler48 (main 350 / ambiguous
    114; main_diff_section_beyond34 /
    amb_diff_section_beyond34 keep the compiler47
    distance >= 35 total meaning, main 45337 /
    ambiguous 12581, now split into the diff_3544
    lists plus the diff_section_beyond44 counts,
    main 44987 / ambiguous 12467; a pair with a
    missing section index is not in the diff_3544
    lists and stays in the beyond44 count).  The
    different-section distance 45..54 tier is
    enumerated at compiler49 (main 377 / ambiguous
    108; main_diff_section_beyond44 /
    amb_diff_section_beyond44 keep the compiler48
    distance >= 45 total meaning, main 44987 /
    ambiguous 12467, now split into the diff_4554
    lists plus the diff_section_beyond54 counts,
    main 44610 / ambiguous 12359; a pair with a
    missing section index is not in the diff_4554
    lists and stays in the beyond54 count).  The
    different-section distance 55..63 tier is
    enumerated at compiler50 (main 356 / ambiguous
    114; main_diff_section_beyond54 /
    amb_diff_section_beyond54 keep the compiler49
    distance >= 55 total meaning, main 44610 /
    ambiguous 12359, now split into the diff_5563
    lists plus the diff_section_beyond63 counts,
    main 44254 / ambiguous 12245; a pair with a
    missing section index is not in the diff_5563
    lists and stays in the beyond63 count).  The
    different-section distance 64..71 tier is
    enumerated at compiler51 (main 378 / ambiguous
    98; main_diff_section_beyond63 /
    amb_diff_section_beyond63 keep the compiler50
    distance >= 64 total meaning, main 44254 /
    ambiguous 12245, now split into the diff_6471
    lists plus the diff_section_beyond71 counts,
    main 43876 / ambiguous 12147; a pair with a
    missing section index is not in the diff_6471
    lists and stays in the beyond71 count).  The
    different-section distance 72..79 tier is
    enumerated at compiler52 (main 349 / ambiguous
    90; main_diff_section_beyond71 /
    amb_diff_section_beyond71 keep the compiler51
    distance >= 72 total meaning, main 43876 /
    ambiguous 12147, now split into the diff_7279
    lists plus the diff_section_beyond79 counts,
    main 43527 / ambiguous 12057; a pair with a
    missing section index is not in the diff_7279
    lists and stays in the beyond79 count).  The
    different-section distance 80..86 tier is
    enumerated at compiler53 (main 336 / ambiguous
    113; main_diff_section_beyond79 /
    amb_diff_section_beyond79 keep the compiler52
    distance >= 80 total meaning, main 43527 /
    ambiguous 12057, now split into the diff_8086
    lists plus the diff_section_beyond86 counts,
    main 43191 / ambiguous 11944; a pair with a
    missing section index is not in the diff_8086
    lists and stays in the beyond86 count).  The
    different-section distance 87..95 tier is
    enumerated at compiler54 (main 317 / ambiguous
    139; main_diff_section_beyond86 /
    amb_diff_section_beyond86 keep the compiler53
    distance >= 87 total meaning, main 43191 /
    ambiguous 11944, now split into the diff_8795
    lists plus the diff_section_beyond95 counts,
    main 42874 / ambiguous 11805; a pair with a
    missing section index is not in the diff_8795
    lists and stays in the beyond95 count).  The
    different-section distance 96..104 tier is
    enumerated at compiler55 (main 362 / ambiguous
    115; main_diff_section_beyond95 /
    amb_diff_section_beyond95 keep the compiler54
    distance >= 96 total meaning, main 42874 /
    ambiguous 11805, now split into the diff_96104
    lists plus the diff_section_beyond104 counts,
    main 42512 / ambiguous 11690; a pair with a
    missing section index is not in the diff_96104
    lists and stays in the beyond104 count).  The
    different-section distance 105..112 tier is
    enumerated at compiler56 (main 364 / ambiguous
    116; main_diff_section_beyond104 /
    amb_diff_section_beyond104 keep the compiler55
    distance >= 105 total meaning, main 42512 /
    ambiguous 11690, now split into the diff_105112
    lists plus the diff_section_beyond112 counts,
    main 42148 / ambiguous 11574; a pair with a
    missing section index is not in the diff_105112
    lists and stays in the beyond112 count).  The
    different-section distance 113..121 tier is
    enumerated at compiler57 (main 373 / ambiguous
    94; main_diff_section_beyond112 /
    amb_diff_section_beyond112 keep the compiler56
    distance >= 113 total meaning, main 42148 /
    ambiguous 11574, now split into the diff_113121
    lists plus the diff_section_beyond121 counts,
    main 41775 / ambiguous 11480; a pair with a
    missing section index is not in the diff_113121
    lists and stays in the beyond121 count).  The
    different-section distance 122..130 tier is
    enumerated at compiler58 (main 357 / ambiguous
    103; main_diff_section_beyond121 /
    amb_diff_section_beyond121 keep the compiler57
    distance >= 122 total meaning, main 41775 /
    ambiguous 11480, now split into the diff_122130
    lists plus the diff_section_beyond130 counts,
    main 41418 / ambiguous 11377; a pair with a
    missing section index is not in the diff_122130
    lists and stays in the beyond130 count).  The
    different-section distance 131..139 tier is
    enumerated at compiler59 (main 369 / ambiguous
    113; main_diff_section_beyond130 /
    amb_diff_section_beyond130 keep the compiler58
    distance >= 131 total meaning, main 41418 /
    ambiguous 11377, now split into the diff_131139
    lists plus the diff_section_beyond139 counts,
    main 41049 / ambiguous 11264; a pair with a
    missing section index is not in the diff_131139
    lists and stays in the beyond139 count).  The
    different-section distance 140..151 tier is
    enumerated at compiler62 (main 376 / ambiguous
    83; main_diff_section_beyond139 /
    amb_diff_section_beyond139 keep the compiler59
    distance >= 140 total meaning, main 41049 /
    ambiguous 11264, now split into the diff_140151
    lists plus the diff_section_beyond151 counts,
    main 40673 / ambiguous 11181; a pair with a
    missing section index is not in the diff_140151
    lists and stays in the beyond151 count).  The
    different-section distance 152..161 tier is
    enumerated at compiler63 (main 346 / ambiguous
    118; main_diff_section_beyond151 /
    amb_diff_section_beyond151 keep the compiler62
    distance >= 152 total meaning, main 40673 /
    ambiguous 11181, now split into the diff_152161
    lists plus the diff_section_beyond161 counts,
    main 40327 / ambiguous 11063; a pair with a
    missing section index is not in the diff_152161
    lists and stays in the beyond161 count).  The
    different-section distance 162..169 tier is
    enumerated at compiler64 (main 326 / ambiguous
    124; main_diff_section_beyond161 /
    amb_diff_section_beyond161 keep the compiler63
    distance >= 162 total meaning, main 40327 /
    ambiguous 11063, now split into the diff_162169
    lists plus the diff_section_beyond169 counts,
    main 40001 / ambiguous 10939; a pair with a
    missing section index is not in the diff_162169
    lists and stays in the beyond169 count).  The
    different-section distance 170..176 tier is
    enumerated at compiler65 (main 370 / ambiguous
    102; main_diff_section_beyond169 /
    amb_diff_section_beyond169 keep the compiler64
    distance >= 170 total meaning, main 40001 /
    ambiguous 10939, now split into the diff_170176
    lists plus the diff_section_beyond176 counts,
    main 39631 / ambiguous 10837; a pair with a
    missing section index is not in the diff_170176
    lists and stays in the beyond176 count).  The
    different-section distance 177..183 tier is
    enumerated at compiler66 (main 417 / ambiguous
    80; main_diff_section_beyond176 /
    amb_diff_section_beyond176 keep the compiler65
    distance >= 177 total meaning, main 39631 /
    ambiguous 10837, now split into the diff_177183
    lists plus the diff_section_beyond183 counts,
    main 39214 / ambiguous 10757; a pair with a
    missing section index is not in the diff_177183
    lists and stays in the beyond183 count).  Only
    the different-section distance >= 184 tier stays
    UNADJUDICATED."""
    def live(c):
        return not c["mention"] and not c["historical"]

    def tier(x, y):
        if x["line"] == y["line"]:
            return "same_line"
        if x["sec_idx"] is not None \
                and x["sec_idx"] == y["sec_idx"]:
            if abs(x["line"] - y["line"]) <= 2:
                return "near"
            if abs(x["line"] - y["line"]) <= 6:
                return "mid"
            if abs(x["line"] - y["line"]) <= 20:
                return "far720"
            if abs(x["line"] - y["line"]) <= 34:
                return "far2134"
            if abs(x["line"] - y["line"]) <= 60:
                return "far3560"
            return "far61plus"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 20:
            return "diff_near20"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 34:
            return "diff_2134"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 44:
            return "diff_3544"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 54:
            return "diff_4554"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 63:
            return "diff_5563"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 71:
            return "diff_6471"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 79:
            return "diff_7279"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 86:
            return "diff_8086"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 95:
            return "diff_8795"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 104:
            return "diff_96104"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 112:
            return "diff_105112"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 121:
            return "diff_113121"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 130:
            return "diff_122130"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 139:
            return "diff_131139"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 151:
            return "diff_140151"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 161:
            return "diff_152161"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 169:
            return "diff_162169"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 176:
            return "diff_170176"
        if x["sec_idx"] is not None \
                and y["sec_idx"] is not None \
                and abs(x["line"] - y["line"]) <= 183:
            return "diff_177183"
        return "diff_section"

    main = {"same_line": [], "near": [], "mid": [],
            "far720": [], "far2134": [], "far3560": [],
            "far61plus": [], "diff_near20": [],
            "diff_2134": [], "diff_3544": [],
            "diff_4554": [], "diff_5563": [],
            "diff_6471": [], "diff_7279": [],
            "diff_8086": [], "diff_8795": [],
            "diff_96104": [], "diff_105112": [],
            "diff_113121": [], "diff_122130": [],
            "diff_131139": [], "diff_140151": [],
            "diff_152161": [], "diff_162169": [],
            "diff_170176": [], "diff_177183": [],
            "diff_section": 0}
    musts = [i for i, c in enumerate(clauses)
             if live(c) and c["modality"] == "must"]
    mustnots = [i for i, c in enumerate(clauses)
                if live(c) and c["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            x, y = clauses[a], clauses[b]
            if not shares_no_token(x, y):
                continue
            t = tier(x, y)
            if t in ("same_line", "near", "mid",
                     "far720", "far2134", "far3560",
                     "far61plus", "diff_near20",
                     "diff_2134", "diff_3544",
                     "diff_4554", "diff_5563",
                     "diff_6471", "diff_7279",
                     "diff_8086", "diff_8795",
                     "diff_96104", "diff_105112",
                     "diff_113121", "diff_122130",
                     "diff_131139", "diff_140151",
                     "diff_152161", "diff_162169",
                     "diff_170176", "diff_177183"):
                main[t].append((a, b))
            else:
                main[t] += 1
    amb_tiers = {"same_line": [], "near": [], "mid": [],
                 "far720": [], "far2134": [],
                 "far3560": [], "far61plus": [],
                 "diff_near20": [], "diff_2134": [],
                 "diff_3544": [], "diff_4554": [],
                 "diff_5563": [], "diff_6471": [],
                 "diff_7279": [], "diff_8086": [],
                 "diff_8795": [], "diff_96104": [],
                 "diff_105112": [], "diff_113121": [],
                 "diff_122130": [], "diff_131139": [],
                 "diff_140151": [], "diff_152161": [],
                 "diff_162169": [], "diff_170176": [],
                 "diff_177183": [], "diff_section": 0}
    for ai, x in enumerate(amb):
        if x["historical"]:
            continue
        opp = AMB_OPPOSITE[x["amb_name"]]
        for ci, y in enumerate(clauses):
            if y["modality"] != opp or not live(y):
                continue
            if not shares_no_token(x, y):
                continue
            t = tier(x, y)
            if t in ("same_line", "near", "mid",
                     "far720", "far2134", "far3560",
                     "far61plus", "diff_near20",
                     "diff_2134", "diff_3544",
                     "diff_4554", "diff_5563",
                     "diff_6471", "diff_7279",
                     "diff_8086", "diff_8795",
                     "diff_96104", "diff_105112",
                     "diff_113121", "diff_122130",
                     "diff_131139", "diff_140151",
                     "diff_152161", "diff_162169",
                     "diff_170176", "diff_177183"):
                amb_tiers[t].append((ai, ci))
            else:
                amb_tiers[t] += 1
    return dict(main_same_line=main["same_line"],
                main_near=main["near"],
                main_mid=main["mid"],
                main_far720=main["far720"],
                main_far2134=main["far2134"],
                main_far3560=main["far3560"],
                main_far61plus=main["far61plus"],
                main_same_section_far=len(main["mid"])
                + len(main["far720"])
                + len(main["far2134"])
                + len(main["far3560"])
                + len(main["far61plus"]),
                main_same_section_farther=len(
                    main["far720"])
                + len(main["far2134"])
                + len(main["far3560"])
                + len(main["far61plus"]),
                main_same_section_beyond20=len(
                    main["far2134"])
                + len(main["far3560"])
                + len(main["far61plus"]),
                main_same_section_beyond34=len(
                    main["far3560"])
                + len(main["far61plus"]),
                main_same_section_beyond60=len(
                    main["far61plus"]),
                main_diff_near20=main["diff_near20"],
                main_diff_2134=main["diff_2134"],
                main_diff_3544=main["diff_3544"],
                main_diff_4554=main["diff_4554"],
                main_diff_5563=main["diff_5563"],
                main_diff_6471=main["diff_6471"],
                main_diff_7279=main["diff_7279"],
                main_diff_8086=main["diff_8086"],
                main_diff_8795=main["diff_8795"],
                main_diff_96104=main["diff_96104"],
                main_diff_105112=main["diff_105112"],
                main_diff_113121=main["diff_113121"],
                main_diff_122130=main["diff_122130"],
                main_diff_131139=main["diff_131139"],
                main_diff_140151=main["diff_140151"],
                main_diff_152161=main["diff_152161"],
                main_diff_162169=main["diff_162169"],
                main_diff_170176=main["diff_170176"],
                main_diff_177183=main["diff_177183"],
                main_diff_section=len(main["diff_near20"])
                + len(main["diff_2134"])
                + len(main["diff_3544"])
                + len(main["diff_4554"])
                + len(main["diff_5563"])
                + len(main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond20=len(
                    main["diff_2134"])
                + len(main["diff_3544"])
                + len(main["diff_4554"])
                + len(main["diff_5563"])
                + len(main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond34=len(
                    main["diff_3544"])
                + len(main["diff_4554"])
                + len(main["diff_5563"])
                + len(main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond44=len(
                    main["diff_4554"])
                + len(main["diff_5563"])
                + len(main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond54=len(
                    main["diff_5563"])
                + len(main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond63=len(
                    main["diff_6471"])
                + len(main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond71=len(
                    main["diff_7279"])
                + len(main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond79=len(
                    main["diff_8086"])
                + len(main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond86=len(
                    main["diff_8795"])
                + len(main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond95=len(
                    main["diff_96104"])
                + len(main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond104=len(
                    main["diff_105112"])
                + len(main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond112=len(
                    main["diff_113121"])
                + len(main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond121=len(
                    main["diff_122130"])
                + len(main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond130=len(
                    main["diff_131139"])
                + len(main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond139=len(
                    main["diff_140151"])
                + len(main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond151=len(
                    main["diff_152161"])
                + len(main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond161=len(
                    main["diff_162169"])
                + len(main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond169=len(
                    main["diff_170176"])
                + len(main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond176=len(
                    main["diff_177183"])
                + main["diff_section"],
                main_diff_section_beyond183=main[
                    "diff_section"],
                amb_same_line=amb_tiers["same_line"],
                amb_near=amb_tiers["near"],
                amb_mid=amb_tiers["mid"],
                amb_far720=amb_tiers["far720"],
                amb_far2134=amb_tiers["far2134"],
                amb_far3560=amb_tiers["far3560"],
                amb_far61plus=amb_tiers["far61plus"],
                amb_same_section_far=len(amb_tiers["mid"])
                + len(amb_tiers["far720"])
                + len(amb_tiers["far2134"])
                + len(amb_tiers["far3560"])
                + len(amb_tiers["far61plus"]),
                amb_same_section_farther=len(
                    amb_tiers["far720"])
                + len(amb_tiers["far2134"])
                + len(amb_tiers["far3560"])
                + len(amb_tiers["far61plus"]),
                amb_same_section_beyond20=len(
                    amb_tiers["far2134"])
                + len(amb_tiers["far3560"])
                + len(amb_tiers["far61plus"]),
                amb_same_section_beyond34=len(
                    amb_tiers["far3560"])
                + len(amb_tiers["far61plus"]),
                amb_same_section_beyond60=len(
                    amb_tiers["far61plus"]),
                amb_diff_near20=amb_tiers["diff_near20"],
                amb_diff_2134=amb_tiers["diff_2134"],
                amb_diff_3544=amb_tiers["diff_3544"],
                amb_diff_4554=amb_tiers["diff_4554"],
                amb_diff_5563=amb_tiers["diff_5563"],
                amb_diff_6471=amb_tiers["diff_6471"],
                amb_diff_7279=amb_tiers["diff_7279"],
                amb_diff_8086=amb_tiers["diff_8086"],
                amb_diff_8795=amb_tiers["diff_8795"],
                amb_diff_96104=amb_tiers["diff_96104"],
                amb_diff_105112=amb_tiers["diff_105112"],
                amb_diff_113121=amb_tiers["diff_113121"],
                amb_diff_122130=amb_tiers["diff_122130"],
                amb_diff_131139=amb_tiers["diff_131139"],
                amb_diff_140151=amb_tiers["diff_140151"],
                amb_diff_152161=amb_tiers["diff_152161"],
                amb_diff_162169=amb_tiers["diff_162169"],
                amb_diff_170176=amb_tiers["diff_170176"],
                amb_diff_177183=amb_tiers["diff_177183"],
                amb_diff_section=len(
                    amb_tiers["diff_near20"])
                + len(amb_tiers["diff_2134"])
                + len(amb_tiers["diff_3544"])
                + len(amb_tiers["diff_4554"])
                + len(amb_tiers["diff_5563"])
                + len(amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond20=len(
                    amb_tiers["diff_2134"])
                + len(amb_tiers["diff_3544"])
                + len(amb_tiers["diff_4554"])
                + len(amb_tiers["diff_5563"])
                + len(amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond34=len(
                    amb_tiers["diff_3544"])
                + len(amb_tiers["diff_4554"])
                + len(amb_tiers["diff_5563"])
                + len(amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond44=len(
                    amb_tiers["diff_4554"])
                + len(amb_tiers["diff_5563"])
                + len(amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond54=len(
                    amb_tiers["diff_5563"])
                + len(amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond63=len(
                    amb_tiers["diff_6471"])
                + len(amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond71=len(
                    amb_tiers["diff_7279"])
                + len(amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond79=len(
                    amb_tiers["diff_8086"])
                + len(amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond86=len(
                    amb_tiers["diff_8795"])
                + len(amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond95=len(
                    amb_tiers["diff_96104"])
                + len(amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond104=len(
                    amb_tiers["diff_105112"])
                + len(amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond112=len(
                    amb_tiers["diff_113121"])
                + len(amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond121=len(
                    amb_tiers["diff_122130"])
                + len(amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond130=len(
                    amb_tiers["diff_131139"])
                + len(amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond139=len(
                    amb_tiers["diff_140151"])
                + len(amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond151=len(
                    amb_tiers["diff_152161"])
                + len(amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond161=len(
                    amb_tiers["diff_162169"])
                + len(amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond169=len(
                    amb_tiers["diff_170176"])
                + len(amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond176=len(
                    amb_tiers["diff_177183"])
                + amb_tiers["diff_section"],
                amb_diff_section_beyond183=amb_tiers[
                    "diff_section"])


def candidates(clauses):
    duty, prohib = set(), set()
    for c in clauses:
        if c["mention"] or c["historical"]:
            continue
        if c["modality"] == "must":
            duty.update(c["th_emit"])
        elif c["modality"] == "mustNot":
            prohib.update(c["th_emit"])
    return sorted(duty & prohib)


def codeless_eligible(c):
    return (c["modality"] in ("must", "mustNot")
            and not c["mention"] and not c["historical"]
            and not c["th_emit"] and not c["th_mention"])


def cond_overlap_class(a, b):
    """0 both unconditional, 1 one unconditional,
    2 both conditional with shared facet or unknown facet,
    3 both conditional with disjoint known facets.
    Class 3 is a classification for adjudication only; it is
    not a proof that the conditions are disjoint."""
    if not a["has_cond"] and not b["has_cond"]:
        return 0
    if not a["has_cond"] or not b["has_cond"]:
        return 1
    if a["cond_mask"] == 0 or b["cond_mask"] == 0 \
            or (a["cond_mask"] & b["cond_mask"]):
        return 2
    return 3


def codeless_analysis(clauses):
    """Annotate each clause with specific/generic/surface
    token ids and return candidate pairs plus statistics.

    Specific candidate (round 6): code-less must x mustNot
    sharing a specific backtick object token (df 2..5 among
    code-less must/mustNot clauses).  Generic candidate
    (round 7): sharing a generic backtick token (df > 5)
    and no specific token; enumerated explicitly instead of
    only counted.  Surface candidate (round 7): at least one
    side token-less (no backtick object token), no shared
    backtick token, sharing a surface token (df 2..5).
    The three channels are disjoint by construction."""
    import collections
    eligible = [i for i, c in enumerate(clauses)
                if codeless_eligible(c)]
    df = collections.Counter()
    sdf = collections.Counter()
    for i in eligible:
        for t in clauses[i]["obj_tokens"]:
            df[t] += 1
        for t in clauses[i]["surface_tokens"]:
            sdf[t] += 1
    specific = sorted(t for t, n in df.items()
                      if 2 <= n <= SPECIFIC_DF_MAX)
    generic = sorted(t for t, n in df.items()
                     if n > SPECIFIC_DF_MAX)
    surface = sorted(t for t, n in sdf.items()
                     if 2 <= n <= SURFACE_DF_MAX)
    # Round 11: overflow dictionary (df > 5) and its band
    # tier (df 6..8), for the signal-subset masks.
    surface_overflow_tokens = sorted(
        t for t, n in sdf.items() if n > SURFACE_DF_MAX)
    surface_band_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_DF_MAX < n <= SURFACE_BAND_DF_MAX)
    # Compiler28: next band tier (df 9..11) inside the
    # overflow dictionary, for the gated band2 masks.
    surface_band2_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_BAND_DF_MAX < n
        <= SURFACE_BAND2_DF_MAX)
    # Compiler29: next band tier (df 12..16) inside the
    # overflow dictionary, for the gated band3 masks.
    surface_band3_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_BAND2_DF_MAX < n
        <= SURFACE_BAND3_DF_MAX)
    # Compiler30: next band tier (df 17..18) inside the
    # overflow dictionary, for the gated band4 masks.
    surface_band4_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_BAND3_DF_MAX < n
        <= SURFACE_BAND4_DF_MAX)
    # Compiler31: next band tier (df 19..38) inside the
    # overflow dictionary, for the gated band5 masks.
    surface_band5_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_BAND4_DF_MAX < n
        <= SURFACE_BAND5_DF_MAX)
    # Compiler32: next band tier (df 39..54) inside the
    # overflow dictionary, for the gated band6 masks.
    surface_band6_tokens = sorted(
        t for t, n in sdf.items()
        if SURFACE_BAND5_DF_MAX < n
        <= SURFACE_BAND6_DF_MAX)
    # Compiler34: next band tier (df > 54, no upper
    # edge) inside the overflow dictionary, for the
    # gated band7 masks.  Together with the df 2..5
    # surface dictionary and band..band6 this partitions
    # every dictionary (df >= 2) surface token.
    surface_band7_tokens = sorted(
        t for t, n in sdf.items()
        if n > SURFACE_BAND6_DF_MAX)
    spec_id = {t: i for i, t in enumerate(specific)}
    gen_id = {t: i for i, t in enumerate(generic)}
    surf_id = {t: i for i, t in enumerate(surface)}
    over_id = {t: i for i, t in
               enumerate(surface_overflow_tokens)}
    for c in clauses:
        c["specific_obj_token_ids"] = sorted(
            spec_id[t] for t in c["obj_tokens"] if t in spec_id)
        c["generic_obj_token_ids"] = sorted(
            gen_id[t] for t in c["obj_tokens"] if t in gen_id)
        c["surface_token_ids"] = sorted(
            surf_id[t] for t in c["surface_tokens"]
            if t in surf_id)
        # Bitmask form for Lean: list any/in over ~20-50 ids
        # per clause does not decide within heartbeat limits
        # (224 x 125 pairs); a Nat mask AND does.
        c["surface_token_mask"] = sum(
            1 << i for i in c["surface_token_ids"])
        c["surface_overflow_token_mask"] = sum(
            1 << over_id[t] for t in c["surface_tokens"]
            if t in over_id)
    pairs, generic_pairs, surface_pairs = [], [], []
    musts = [i for i in eligible
             if clauses[i]["modality"] == "must"]
    mustnots = [i for i in eligible
                if clauses[i]["modality"] == "mustNot"]
    for a in musts:
        for b in mustnots:
            shared = clauses[a]["obj_tokens"] \
                & clauses[b]["obj_tokens"]
            shared_spec = sorted(t for t in shared
                                 if t in spec_id)
            if shared_spec:
                pairs.append((a, b, shared_spec))
                continue
            shared_gen = sorted(t for t in shared
                                if t in gen_id)
            if shared_gen:
                generic_pairs.append((a, b, shared_gen))
                continue
            if shared:
                # Shared df=1 token is impossible for two
                # eligible clauses; guard the invariant.
                raise AssertionError((a, b, shared))
            if clauses[a]["obj_tokens"] \
                    and clauses[b]["obj_tokens"]:
                continue
            shared_surf = sorted(
                t for t in clauses[a]["surface_tokens"]
                & clauses[b]["surface_tokens"]
                if t in surf_id)
            if shared_surf:
                surface_pairs.append((a, b, shared_surf))
    tokenless = [i for i in eligible
                 if not clauses[i]["obj_tokens"]]
    # Round 10 counted the surface-overflow destination
    # (pairs sharing only a df > 5 surface token); round 11
    # enumerates it in Python for mechanical classification
    # and extracts the signal subset (band/multi/line/section) for
    # Lean enumeration + adjudication.  The residual stays
    # counted, not enumerated in Lean.
    overflow_pairs = []
    for a in musts:
        for b in mustnots:
            if clauses[a]["obj_tokens"] \
                    & clauses[b]["obj_tokens"]:
                continue
            if clauses[a]["obj_tokens"] \
                    and clauses[b]["obj_tokens"]:
                continue
            shared_surf = clauses[a]["surface_tokens"] \
                & clauses[b]["surface_tokens"]
            if any(t in surf_id for t in shared_surf):
                continue
            shared_over = sorted(
                t for t in shared_surf
                if sdf.get(t, 0) > SURFACE_DF_MAX)
            if shared_over:
                overflow_pairs.append((a, b, shared_over))
    surface_overflow = len(overflow_pairs)
    (overflow_signal_pairs, overflow_adjudicated_pairs,
     overflow_subset_pairs,
     overflow_residual_pairs) = overflow_partition(
        overflow_pairs, sdf, clauses, clauses)
    # Compiler21: overflow tokens carrying the adjudicated
    # extension signal (df 9..38 band or adjudicated word),
    # for the Lean surfaceAdjudicatedOverflowMask.
    surface_adjudicated_tokens = sorted(
        t for t in surface_overflow_tokens
        if adjudicated_overflow_signal([t], sdf))
    boundary = dict(
        specific=boundary_dependent(
            [ts for _a, _b, ts in pairs], df,
            (2, SPECIFIC_DF_MAX)),
        generic=boundary_dependent(
            [ts for _a, _b, ts in generic_pairs], df,
            (SPECIFIC_DF_MAX + 1,)),
        surface=boundary_dependent(
            [ts for _a, _b, ts in surface_pairs], sdf,
            (2, SURFACE_DF_MAX)))
    return dict(eligible=eligible, df=df, sdf=sdf,
                surface_overflow=surface_overflow,
                surface_overflow_tokens=surface_overflow_tokens,
                surface_band_tokens=surface_band_tokens,
                surface_band2_tokens=surface_band2_tokens,
                surface_band3_tokens=surface_band3_tokens,
                surface_band4_tokens=surface_band4_tokens,
                surface_band5_tokens=surface_band5_tokens,
                surface_band6_tokens=surface_band6_tokens,
                surface_band7_tokens=surface_band7_tokens,
                overflow_pairs=overflow_pairs,
                overflow_signal_pairs=overflow_signal_pairs,
                overflow_adjudicated_pairs=
                overflow_adjudicated_pairs,
                overflow_subset_pairs=overflow_subset_pairs,
                overflow_residual_pairs=
                overflow_residual_pairs,
                surface_adjudicated_tokens=
                surface_adjudicated_tokens,
                boundary=boundary,
                specific=specific, generic=generic,
                surface=surface, pairs=pairs,
                generic_pairs=generic_pairs,
                generic_only=len(generic_pairs),
                surface_pairs=surface_pairs,
                tokenless=tokenless,
                n_must=len(musts), n_mustnot=len(mustnots))


def pair_classification(clauses, pairs):
    """Mechanical classification of candidate pairs for
    adjudication grouping (round 7): counts by condition-
    overlap class, same section/line, subject-mask overlap,
    same primary subject, and distinct must/mustNot clauses.
    Classification only; it prunes nothing and decides
    nothing."""
    import collections
    classes = [0, 0, 0, 0]
    for a, b, _t in pairs:
        classes[cond_overlap_class(clauses[a], clauses[b])] += 1
    return dict(
        n=len(pairs), cond_classes=classes,
        same_section=sum(1 for a, b, _t in pairs
                         if clauses[a]["sec_idx"]
                         == clauses[b]["sec_idx"]),
        same_line=sum(1 for a, b, _t in pairs
                      if clauses[a]["line"]
                      == clauses[b]["line"]),
        subject_overlap=sum(
            1 for a, b, _t in pairs
            if clauses[a]["subject_mask"]
            & clauses[b]["subject_mask"]),
        primary_same=sum(
            1 for a, b, _t in pairs
            if clauses[a]["primary_subject"]
            and clauses[a]["primary_subject"]
            == clauses[b]["primary_subject"]),
        distinct_must=len({a for a, _b, _t in pairs}),
        distinct_mustnot=len({b for _a, b, _t in pairs}),
        shared_token_counts=dict(collections.Counter(
            t for _a, _b, toks in pairs for t in toks)))


def lean_str(s):
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append("\\x%02x" % ord(ch))
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def generate(spec_text):
    sha = hashlib.sha256(spec_text.encode("utf-8")).hexdigest()
    changelog_line, sections, clauses = extract(spec_text)
    cand = candidates(clauses)
    counts = {m: sum(1 for c in clauses if c["modality"] == m)
              for m in ("must", "mustNot", "may", "should",
                        "shouldNot")}
    kinds = {k: sum(1 for c in clauses if c["kind"] == k)
             for k in (0, 1, 2)}
    n_mention = sum(1 for c in clauses if c["mention"])
    n_hist = sum(1 for c in clauses if c["historical"])
    n_cond = sum(1 for c in clauses if c["has_cond"])
    n_actor = sum(1 for c in clauses if c["actor"] != 0)
    n_th = sum(1 for c in clauses if c["th_emit"] or c["th_mention"])
    analysis = codeless_analysis(clauses)
    n_subj = sum(1 for c in clauses if c["subject_mask"])
    n_subj_multi = sum(1 for c in clauses
                       if bin(c["subject_mask"]).count("1") > 1)
    n_cond_facet = sum(1 for c in clauses if c["cond_mask"])
    n_cond_nums = sum(1 for c in clauses if c["cond_nums"])
    pair_classes = [0, 0, 0, 0]
    pair_subj_overlap = 0
    pair_same_line = 0
    for a, b, _toks in analysis["pairs"]:
        pair_classes[cond_overlap_class(clauses[a],
                                        clauses[b])] += 1
        if clauses[a]["subject_mask"] \
                & clauses[b]["subject_mask"]:
            pair_subj_overlap += 1
        if clauses[a]["line"] == clauses[b]["line"]:
            pair_same_line += 1
    gen_class = pair_classification(clauses,
                                    analysis["generic_pairs"])
    surf_class = pair_classification(clauses,
                                     analysis["surface_pairs"])
    amb, amb_in_marked, amb_in_mention = \
        extract_ambiguous(spec_text)
    amb_analysis = ambiguous_analysis(clauses, amb, analysis)
    # Compiler22 outside-candidate-generation partition and
    # same-line share-nothing slice (header counting only;
    # Lean rows lack the full token sets, see
    # outside_same_line_analysis).
    outside = outside_same_line_analysis(
        clauses, amb, analysis, amb_analysis)
    # Compiler23 gated-surface slice (both sides
    # backticked, shared df 2..5 surface token): unlike
    # the compiler22 slice this is enumerated in Lean,
    # the rows carry every field the predicate needs.
    gated = gated_surface_analysis(clauses, amb, analysis)
    gated_pairs_lean = "[" + ", ".join(
        f"({a}, {b})" for a, b, _t in gated["main_pairs"]) + "]"
    amb_gated_pairs_lean = "[" + ", ".join(
        f"({a}, {b})" for a, b, _t in gated["amb_pairs"]) + "]"
    # Compiler24 gated shared-backtick slice (main 841 /
    # ambiguous 0): enumerated in Lean as
    # gatedObjCandidatePairs; the clause rows carry the
    # specific/generic/rare token lists, thEmit/thMention
    # and mention/historical flags the predicate needs.
    amb_channel = set()
    for rows in (amb_analysis["strong"],
                 amb_analysis["weak_generic_pairs"],
                 amb_analysis["rare_pairs"],
                 amb_analysis["weak_surface_pairs"],
                 amb_analysis["overflow_pairs"]):
        amb_channel |= {(a, b) for a, b, *_t in rows}
    gated_obj = gated_obj_analysis(clauses, amb,
                                   amb_channel)
    # The slice definition must reproduce the compiler22
    # partition category exactly; fail loudly if a future
    # channel change breaks the equivalence instead of
    # silently enumerating a different set.
    assert len(gated_obj["main_pairs"]) == outside[
        "main_partition"].get("gated_shared_obj", 0), (
        len(gated_obj["main_pairs"]),
        outside["main_partition"])
    assert len(gated_obj["amb_pairs"]) == outside[
        "amb_partition"].get("gated_shared_obj", 0), (
        len(gated_obj["amb_pairs"]),
        outside["amb_partition"])
    # Compiler26 df 2..5 tier of the gated shared-surface
    # residual (main 627 / ambiguous 0): enumerated in
    # Lean as gatedCodedSurfaceCandidatePairs; the clause
    # rows carry the surface mask, the specific/generic/
    # rare token lists and thEmit/thMention the predicate
    # needs.  The ambiguous covered set is the channels
    # plus the compiler23 amb gated-surface slice.
    amb_covered = amb_channel | {
        (a, b) for a, b, _t in gated["amb_pairs"]}
    gated_coded = gated_coded_surface_analysis(
        clauses, amb, analysis, amb_covered)
    # Compiler27 df 6..8 band tier of the remaining
    # gated shared-surface residual (main 552 /
    # ambiguous 86): enumerated in Lean as
    # gatedBandSurfaceCandidatePairs /
    # ambGatedBandSurfaceCandidatePairs; the clause rows
    # carry the surface mask, the overflow mask (with
    # surfaceBandMask marking the band tier inside it),
    # the specific/generic/rare token lists and
    # thEmit/thMention the predicates need.
    gated_band = gated_band_surface_analysis(
        clauses, amb, analysis)
    # Compiler28 df 9..11 band tier of the remaining
    # gated shared-surface residual (main 552 /
    # ambiguous 91): enumerated in Lean as
    # gatedBand2SurfaceCandidatePairs /
    # ambGatedBand2SurfaceCandidatePairs; the clause rows
    # carry the surface mask, the overflow mask (with
    # surfaceBandMask / surfaceBand2Mask marking the
    # band tiers inside it), the specific/generic/rare
    # token lists and thEmit/thMention the predicates
    # need.
    gated_band2 = gated_band2_surface_analysis(
        clauses, amb, analysis)
    # Compiler29 df 12..16 band tier of the remaining
    # gated shared-surface residual (main 505 /
    # ambiguous 67): enumerated in Lean as
    # gatedBand3SurfaceCandidatePairs /
    # ambGatedBand3SurfaceCandidatePairs; the clause rows
    # carry the surface mask, the overflow mask (with
    # surfaceBandMask / surfaceBand2Mask /
    # surfaceBand3Mask marking the band tiers inside it),
    # the specific/generic/rare token lists and
    # thEmit/thMention the predicates need.
    gated_band3 = gated_band3_surface_analysis(
        clauses, amb, analysis)
    # Compiler30 df 17..18 band tier of the remaining
    # gated shared-surface residual (main 577 /
    # ambiguous 67): enumerated in Lean as
    # gatedBand4SurfaceCandidatePairs /
    # ambGatedBand4SurfaceCandidatePairs; the clause rows
    # carry the surface mask, the overflow mask (with
    # surfaceBandMask / surfaceBand2Mask /
    # surfaceBand3Mask / surfaceBand4Mask marking the
    # band tiers inside it), the specific/generic/rare
    # token lists and thEmit/thMention the predicates
    # need.
    gated_band4 = gated_band4_surface_analysis(
        clauses, amb, analysis)
    # Compiler31 df 19..38 band tier of the remaining
    # gated shared-surface residual (main 432 /
    # ambiguous 17): enumerated in Lean as
    # gatedBand5SurfaceCandidatePairs /
    # ambGatedBand5SurfaceCandidatePairs; the clause rows
    # carry the surface mask, the overflow mask (with
    # surfaceBandMask / surfaceBand2Mask /
    # surfaceBand3Mask / surfaceBand4Mask /
    # surfaceBand5Mask marking the band tiers inside it),
    # the specific/generic/rare token lists and
    # thEmit/thMention the predicates need.
    gated_band5 = gated_band5_surface_analysis(
        clauses, amb, analysis)
    # Compiler32: the both-backticked sub-tier of the
    # df 39..54 band tier of the remaining gated
    # shared-surface residual (main 403 / ambiguous
    # 303, the single band token being K:グリフ
    # df 54): enumerated in Lean as
    # gatedBand6SurfaceCandidatePairs /
    # ambGatedBand6SurfaceCandidatePairs; the clause
    # rows carry the surface mask, the overflow mask
    # (with surfaceBandMask / surfaceBand2Mask /
    # surfaceBand3Mask / surfaceBand4Mask /
    # surfaceBand5Mask / surfaceBand6Mask marking the
    # band tiers inside it), the specific/generic/rare
    # token lists and thEmit/thMention the predicates
    # need.  The token-less-side remainder of the band
    # (main 335 / ambiguous 0) stays in the residual.
    gated_band6 = gated_band6_surface_analysis(
        clauses, amb, analysis)
    # Compiler33: the token-less-side remainder of the
    # df 39..54 band tier (main 335 / ambiguous 0,
    # completing the band tier with compiler32):
    # enumerated in Lean as
    # gatedBand6TokenlessSurfaceCandidatePairs (main
    # only; the ambiguous token-less remainder is the
    # ambiguous overflow channel); the clause rows
    # already carry the surface mask, the overflow
    # mask with surfaceBand6Mask, the token lists,
    # thEmit/thMention and objTokenCount the predicate
    # needs, so no representation change is required.
    gated_band6_tokenless = \
        gated_band6_tokenless_surface_analysis(
            clauses, amb, analysis)
    # Compiler34: the both-backticked sub-tier of the
    # df > 54 band tier of the remaining gated
    # shared-surface residual (main 508 / ambiguous
    # 275, the single band token being J:場合
    # df 68): enumerated in Lean as
    # gatedBand7SurfaceCandidatePairs /
    # ambGatedBand7SurfaceCandidatePairs; the clause
    # rows carry the surface mask, the overflow mask
    # (with surfaceBandMask / surfaceBand2Mask /
    # surfaceBand3Mask / surfaceBand4Mask /
    # surfaceBand5Mask / surfaceBand6Mask /
    # surfaceBand7Mask marking the band tiers inside
    # it), the specific/generic/rare token lists and
    # thEmit/thMention the predicates need.  The
    # token-less-side remainder of the band (main
    # 1554 / ambiguous 0) stays in the residual.
    gated_band7 = gated_band7_surface_analysis(
        clauses, amb, analysis)
    # Compiler35: the must-side token-less sub-tier
    # of the token-less-side remainder of the df > 54
    # band tier (main 539 / ambiguous 0, the single
    # band token being J:場合 df 68): enumerated in
    # Lean as gatedBand7MustTokenlessSurfaceCandidatePairs
    # (main only); the clause rows already carry the
    # surface mask, the overflow mask with
    # surfaceBand7Mask, the token lists,
    # thEmit/thMention and objTokenCount the predicate
    # needs, so no representation change is required.
    # The must-backticked / mustNot-token-less
    # remainder of the band (main 1015) and the
    # eligible-df 0..1 layer (main 721 / ambiguous 99)
    # stay in the gated residual.
    gated_band7_must_tokenless = \
        gated_band7_must_tokenless_surface_analysis(
            clauses, amb, analysis)
    # Compiler36: the coded-must-only sub-tier of the
    # must-backticked / mustNot-token-less remainder
    # of the df > 54 band tier (main 475 /
    # ambiguous 0, the single band token being J:場合
    # df 68): enumerated in Lean as
    # gatedBand7MustCodedOnlySurfaceCandidatePairs
    # (main only); the clause rows already carry the
    # surface mask, the overflow mask with
    # surfaceBand7Mask, the token lists,
    # thEmit/thMention and objTokenCount the predicate
    # needs, so no representation change is required.
    # The mustNot-coded remainder of the band
    # (main 540) and the eligible-df 0..1 layer
    # (main 721 / ambiguous 99) stay in the gated
    # residual.
    gated_band7_must_coded_only = \
        gated_band7_must_coded_only_surface_analysis(
            clauses, amb, analysis)
    # Compiler37: the mustNot-coded remainder of the
    # must-backticked / mustNot-token-less remainder
    # of the df > 54 band tier (main 540 /
    # ambiguous 0, the single band token being J:場合
    # df 68), completing the band tier: enumerated in
    # Lean as gatedBand7MustNotCodedSurfaceCandidatePairs
    # (main only); the clause rows already carry the
    # surface mask, the overflow mask with
    # surfaceBand7Mask, the token lists,
    # thEmit/thMention and objTokenCount the predicate
    # needs, so no representation change is required.
    # Only the eligible-df 0..1 layer (main 721 /
    # ambiguous 99) stays in the gated residual.
    gated_band7_mustnot_coded = \
        gated_band7_mustnot_coded_surface_analysis(
            clauses, amb, analysis)
    # Compiler38: the eligible-df 0..1 layer (main 721 /
    # ambiguous 99), the last gated tier, enumerated in
    # Lean as gatedLowSurfaceCandidatePairs /
    # ambGatedLowSurfaceCandidatePairs.  This takes the
    # representation change the layer was deferred for,
    # in bounded form: a new dictionary
    # gatedLowSurfaceTokenNames of the eligible-df 0..1
    # surface tokens occurring on both sides of an
    # opposite-modality pair universe (167 tokens on the
    # current spec, against 1981 eligible-df 0..1 tokens
    # overall) and a gatedLowSurfaceTokenMask field on
    # every clause/ambiguous row.  A shared token occurs
    # on both sides by definition, so no shared token is
    # lost.  The gated residual is then main 0 /
    # ambiguous 0.
    gated_low = gated_low_surface_analysis(
        clauses, amb, analysis)
    # Compiler39: the thEmit-sharing category (main 28 /
    # ambiguous 0 outside the channels; the 8 ambiguous
    # thEmit-sharing pairs are already in the strong
    # channel), enumerated in Lean as
    # thEmitCandidatePairs; and the ambiguous forms
    # inside already-marked segments (23 segments / 24
    # form occurrences), inventoried in Lean as
    # markedAmbSegments and adjudicated against the
    # co-occurring marked clause(s) of the same segment.
    # The slice definitions must reproduce the compiler22
    # partition category and the round-9 marked count
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    th_emit = th_emit_analysis(clauses, amb, amb_channel)
    assert len(th_emit["main_pairs"]) == outside[
        "main_partition"].get("th_emit", 0), (
        len(th_emit["main_pairs"]),
        outside["main_partition"])
    assert len(th_emit["amb_pairs"]) == outside[
        "amb_partition"].get("th_emit", 0), (
        len(th_emit["amb_pairs"]),
        outside["amb_partition"])
    marked_amb = marked_amb_analysis(spec_text, clauses)
    assert len(marked_amb) == amb_in_marked, (
        len(marked_amb), amb_in_marked)
    # Compiler40: share-nothing same-section line
    # distance 1..2 tier (main 194 / ambiguous 53),
    # enumerated in Lean as shareNothingNearCandidatePairs
    # / ambShareNothingNearCandidatePairs, plus Lean
    # enumeration of the compiler22 same-line tier
    # (main 87 / ambiguous 23) as
    # shareNothingSameLineCandidatePairs /
    # ambShareNothingSameLineCandidatePairs.  The
    # proximity tiers must reproduce the compiler22
    # nothing_* partition categories exactly; fail
    # loudly if a future channel/lexicon change breaks
    # the equivalence.
    share_nothing = share_nothing_near_analysis(
        clauses, amb)
    assert len(share_nothing["main_same_line"]) == outside[
        "main_partition"].get("nothing_same_line", 0), (
        len(share_nothing["main_same_line"]),
        outside["main_partition"])
    assert len(share_nothing["amb_same_line"]) == outside[
        "amb_partition"].get("nothing_same_line", 0), (
        len(share_nothing["amb_same_line"]),
        outside["amb_partition"])
    assert len(share_nothing["main_near"]) \
        + share_nothing["main_same_section_far"] \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            share_nothing["main_same_section_far"],
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + share_nothing["amb_same_section_far"] \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            share_nothing["amb_same_section_far"],
            outside["amb_partition"])
    assert share_nothing["main_diff_section"] \
        == outside["main_partition"].get(
            "nothing_diff_section", 0), (
            share_nothing["main_diff_section"],
            outside["main_partition"])
    assert share_nothing["amb_diff_section"] \
        == outside["amb_partition"].get(
            "nothing_diff_section", 0), (
            share_nothing["amb_diff_section"],
            outside["amb_partition"])
    # Compiler41: the distance 3..6 tier (main 307 /
    # ambiguous 87), enumerated in Lean as
    # shareNothingDist36CandidatePairs /
    # ambShareNothingDist36CandidatePairs.  Near + mid +
    # farther must reproduce the compiler22
    # nothing_same_section category and mid + farther
    # the compiler40 distance >= 3 remainder exactly;
    # fail loudly if a future channel/lexicon change
    # breaks the equivalence.
    assert len(share_nothing["main_mid"]) \
        + share_nothing["main_same_section_farther"] \
        == share_nothing["main_same_section_far"], (
            len(share_nothing["main_mid"]),
            share_nothing["main_same_section_farther"],
            share_nothing["main_same_section_far"])
    assert len(share_nothing["amb_mid"]) \
        + share_nothing["amb_same_section_farther"] \
        == share_nothing["amb_same_section_far"], (
            len(share_nothing["amb_mid"]),
            share_nothing["amb_same_section_farther"],
            share_nothing["amb_same_section_far"])
    assert len(share_nothing["main_near"]) \
        + len(share_nothing["main_mid"]) \
        + share_nothing["main_same_section_farther"] \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            len(share_nothing["main_mid"]),
            share_nothing["main_same_section_farther"],
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + len(share_nothing["amb_mid"]) \
        + share_nothing["amb_same_section_farther"] \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            len(share_nothing["amb_mid"]),
            share_nothing["amb_same_section_farther"],
            outside["amb_partition"])
    # Compiler42: the distance 7..20 tier (main 318 /
    # ambiguous 79), enumerated in Lean as
    # shareNothingDist720CandidatePairs /
    # ambShareNothingDist720CandidatePairs.  The
    # distance 7..20 lists plus the distance >= 21
    # counts must reproduce the compiler41 distance
    # >= 7 remainder, and near + mid + far720 +
    # beyond20 the compiler22 nothing_same_section
    # category, exactly; fail loudly if a future
    # channel/lexicon change breaks the equivalence.
    assert len(share_nothing["main_far720"]) \
        + share_nothing["main_same_section_beyond20"] \
        == share_nothing["main_same_section_farther"], (
            len(share_nothing["main_far720"]),
            share_nothing["main_same_section_beyond20"],
            share_nothing["main_same_section_farther"])
    assert len(share_nothing["amb_far720"]) \
        + share_nothing["amb_same_section_beyond20"] \
        == share_nothing["amb_same_section_farther"], (
            len(share_nothing["amb_far720"]),
            share_nothing["amb_same_section_beyond20"],
            share_nothing["amb_same_section_farther"])
    assert len(share_nothing["main_near"]) \
        + len(share_nothing["main_mid"]) \
        + len(share_nothing["main_far720"]) \
        + share_nothing["main_same_section_beyond20"] \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            len(share_nothing["main_mid"]),
            len(share_nothing["main_far720"]),
            share_nothing["main_same_section_beyond20"],
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + len(share_nothing["amb_mid"]) \
        + len(share_nothing["amb_far720"]) \
        + share_nothing["amb_same_section_beyond20"] \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            len(share_nothing["amb_mid"]),
            len(share_nothing["amb_far720"]),
            share_nothing["amb_same_section_beyond20"],
            outside["amb_partition"])
    # Compiler43: the distance 21..34 tier (main 320 /
    # ambiguous 86), enumerated in Lean as
    # shareNothingDist2134CandidatePairs /
    # ambShareNothingDist2134CandidatePairs.  The
    # distance 21..34 lists plus the distance >= 35
    # counts must reproduce the compiler42 distance
    # >= 21 remainder, and near + mid + far720 +
    # far2134 + beyond34 the compiler22
    # nothing_same_section category, exactly; fail
    # loudly if a future channel/lexicon change breaks
    # the equivalence.
    assert len(share_nothing["main_far2134"]) \
        + share_nothing["main_same_section_beyond34"] \
        == share_nothing["main_same_section_beyond20"], (
            len(share_nothing["main_far2134"]),
            share_nothing["main_same_section_beyond34"],
            share_nothing["main_same_section_beyond20"])
    assert len(share_nothing["amb_far2134"]) \
        + share_nothing["amb_same_section_beyond34"] \
        == share_nothing["amb_same_section_beyond20"], (
            len(share_nothing["amb_far2134"]),
            share_nothing["amb_same_section_beyond34"],
            share_nothing["amb_same_section_beyond20"])
    assert len(share_nothing["main_near"]) \
        + len(share_nothing["main_mid"]) \
        + len(share_nothing["main_far720"]) \
        + len(share_nothing["main_far2134"]) \
        + share_nothing["main_same_section_beyond34"] \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            len(share_nothing["main_mid"]),
            len(share_nothing["main_far720"]),
            len(share_nothing["main_far2134"]),
            share_nothing["main_same_section_beyond34"],
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + len(share_nothing["amb_mid"]) \
        + len(share_nothing["amb_far720"]) \
        + len(share_nothing["amb_far2134"]) \
        + share_nothing["amb_same_section_beyond34"] \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            len(share_nothing["amb_mid"]),
            len(share_nothing["amb_far720"]),
            len(share_nothing["amb_far2134"]),
            share_nothing["amb_same_section_beyond34"],
            outside["amb_partition"])
    # Compiler44: the distance 35..60 tier (main 334 /
    # ambiguous 74), enumerated in Lean as
    # shareNothingDist3560CandidatePairs /
    # ambShareNothingDist3560CandidatePairs.  The
    # distance 35..60 lists plus the distance >= 61
    # counts must reproduce the compiler43 distance
    # >= 35 remainder, and near + mid + far720 +
    # far2134 + far3560 + beyond60 the compiler22
    # nothing_same_section category, exactly; fail
    # loudly if a future channel/lexicon change breaks
    # the equivalence.
    assert len(share_nothing["main_far3560"]) \
        + share_nothing["main_same_section_beyond60"] \
        == share_nothing["main_same_section_beyond34"], (
            len(share_nothing["main_far3560"]),
            share_nothing["main_same_section_beyond60"],
            share_nothing["main_same_section_beyond34"])
    assert len(share_nothing["amb_far3560"]) \
        + share_nothing["amb_same_section_beyond60"] \
        == share_nothing["amb_same_section_beyond34"], (
            len(share_nothing["amb_far3560"]),
            share_nothing["amb_same_section_beyond60"],
            share_nothing["amb_same_section_beyond34"])
    assert len(share_nothing["main_near"]) \
        + len(share_nothing["main_mid"]) \
        + len(share_nothing["main_far720"]) \
        + len(share_nothing["main_far2134"]) \
        + len(share_nothing["main_far3560"]) \
        + share_nothing["main_same_section_beyond60"] \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            len(share_nothing["main_mid"]),
            len(share_nothing["main_far720"]),
            len(share_nothing["main_far2134"]),
            len(share_nothing["main_far3560"]),
            share_nothing["main_same_section_beyond60"],
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + len(share_nothing["amb_mid"]) \
        + len(share_nothing["amb_far720"]) \
        + len(share_nothing["amb_far2134"]) \
        + len(share_nothing["amb_far3560"]) \
        + share_nothing["amb_same_section_beyond60"] \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            len(share_nothing["amb_mid"]),
            len(share_nothing["amb_far720"]),
            len(share_nothing["amb_far2134"]),
            len(share_nothing["amb_far3560"]),
            share_nothing["amb_same_section_beyond60"],
            outside["amb_partition"])
    # Compiler45: the distance >= 61 tier (main 253 /
    # ambiguous 12), enumerated in Lean as
    # shareNothingDist61PlusCandidatePairs /
    # ambShareNothingDist61PlusCandidatePairs.  The
    # distance >= 61 lists must equal the compiler44
    # beyond60 counts, far3560 + far61plus must
    # reproduce the compiler43 distance >= 35 remainder,
    # and near + mid + far720 + far2134 + far3560 +
    # far61plus the compiler22 nothing_same_section
    # category, exactly (exhausting the same-section
    # share-nothing category); fail loudly if a future
    # channel/lexicon change breaks the equivalence.
    assert len(share_nothing["main_far61plus"]) \
        == share_nothing["main_same_section_beyond60"], (
            len(share_nothing["main_far61plus"]),
            share_nothing["main_same_section_beyond60"])
    assert len(share_nothing["amb_far61plus"]) \
        == share_nothing["amb_same_section_beyond60"], (
            len(share_nothing["amb_far61plus"]),
            share_nothing["amb_same_section_beyond60"])
    assert len(share_nothing["main_far3560"]) \
        + len(share_nothing["main_far61plus"]) \
        == share_nothing["main_same_section_beyond34"], (
            len(share_nothing["main_far3560"]),
            len(share_nothing["main_far61plus"]),
            share_nothing["main_same_section_beyond34"])
    assert len(share_nothing["amb_far3560"]) \
        + len(share_nothing["amb_far61plus"]) \
        == share_nothing["amb_same_section_beyond34"], (
            len(share_nothing["amb_far3560"]),
            len(share_nothing["amb_far61plus"]),
            share_nothing["amb_same_section_beyond34"])
    assert len(share_nothing["main_near"]) \
        + len(share_nothing["main_mid"]) \
        + len(share_nothing["main_far720"]) \
        + len(share_nothing["main_far2134"]) \
        + len(share_nothing["main_far3560"]) \
        + len(share_nothing["main_far61plus"]) \
        == outside["main_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["main_near"]),
            len(share_nothing["main_mid"]),
            len(share_nothing["main_far720"]),
            len(share_nothing["main_far2134"]),
            len(share_nothing["main_far3560"]),
            len(share_nothing["main_far61plus"]),
            outside["main_partition"])
    assert len(share_nothing["amb_near"]) \
        + len(share_nothing["amb_mid"]) \
        + len(share_nothing["amb_far720"]) \
        + len(share_nothing["amb_far2134"]) \
        + len(share_nothing["amb_far3560"]) \
        + len(share_nothing["amb_far61plus"]) \
        == outside["amb_partition"].get(
            "nothing_same_section", 0), (
            len(share_nothing["amb_near"]),
            len(share_nothing["amb_mid"]),
            len(share_nothing["amb_far720"]),
            len(share_nothing["amb_far2134"]),
            len(share_nothing["amb_far3560"]),
            len(share_nothing["amb_far61plus"]),
            outside["amb_partition"])
    # Compiler46: the different-section distance 1..20
    # tier (main 386 / ambiguous 74), enumerated in Lean
    # as shareNothingDiffNear20CandidatePairs /
    # ambShareNothingDiffNear20CandidatePairs.  The
    # diff_near20 lists plus the beyond20 counts must
    # reproduce the compiler22 nothing_diff_section
    # category exactly; fail loudly if a future
    # channel/lexicon change breaks the equivalence.
    assert len(share_nothing["main_diff_near20"]) \
        + share_nothing["main_diff_section_beyond20"] \
        == outside["main_partition"].get(
            "nothing_diff_section", 0), (
            len(share_nothing["main_diff_near20"]),
            share_nothing["main_diff_section_beyond20"],
            outside["main_partition"])
    assert len(share_nothing["amb_diff_near20"]) \
        + share_nothing["amb_diff_section_beyond20"] \
        == outside["amb_partition"].get(
            "nothing_diff_section", 0), (
            len(share_nothing["amb_diff_near20"]),
            share_nothing["amb_diff_section_beyond20"],
            outside["amb_partition"])
    # Compiler65: the share-nothing different-section
    # distance 170..176 tier (main 370 / ambiguous 102),
    # enumerated in Lean as
    # shareNothingDiff170176CandidatePairs /
    # ambShareNothingDiff170176CandidatePairs.  The
    # diff_170176 lists plus the beyond176 counts must
    # reproduce the compiler64 beyond169 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_170176"]) \
        + share_nothing["main_diff_section_beyond176"] \
        == share_nothing["main_diff_section_beyond169"], (
            len(share_nothing["main_diff_162169"]),
            len(share_nothing["main_diff_170176"]),
            share_nothing["main_diff_section_beyond176"],
            share_nothing["main_diff_section_beyond169"])
    assert len(share_nothing["amb_diff_170176"]) \
        + share_nothing["amb_diff_section_beyond176"] \
        == share_nothing["amb_diff_section_beyond169"], (
            len(share_nothing["amb_diff_162169"]),
            len(share_nothing["amb_diff_170176"]),
            share_nothing["amb_diff_section_beyond176"],
            share_nothing["amb_diff_section_beyond169"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + share_nothing["main_diff_section_beyond20"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            share_nothing["main_diff_section_beyond20"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + share_nothing["amb_diff_section_beyond20"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            share_nothing["amb_diff_section_beyond20"])
    # Compiler66: the share-nothing different-section
    # distance 177..183 tier (main 417 / ambiguous 80),
    # enumerated in Lean as
    # shareNothingDiff177183CandidatePairs /
    # ambShareNothingDiff177183CandidatePairs.  The
    # diff_177183 lists plus the beyond183 counts must
    # reproduce the compiler65 beyond176 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_177183"]) \
        + share_nothing["main_diff_section_beyond183"] \
        == share_nothing["main_diff_section_beyond176"], (
            len(share_nothing["main_diff_170176"]),
            len(share_nothing["main_diff_177183"]),
            share_nothing["main_diff_section_beyond183"],
            share_nothing["main_diff_section_beyond176"])
    assert len(share_nothing["amb_diff_177183"]) \
        + share_nothing["amb_diff_section_beyond183"] \
        == share_nothing["amb_diff_section_beyond176"], (
            len(share_nothing["amb_diff_170176"]),
            len(share_nothing["amb_diff_177183"]),
            share_nothing["amb_diff_section_beyond183"],
            share_nothing["amb_diff_section_beyond176"])
    # Compiler47: the different-section distance 21..34
    # tier (main 363 / ambiguous 86), enumerated in Lean
    # as shareNothingDiff2134CandidatePairs /
    # ambShareNothingDiff2134CandidatePairs.  The
    # diff_2134 lists plus the beyond34 counts must
    # reproduce the compiler46 beyond20 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_2134"]) \
        + share_nothing["main_diff_section_beyond34"] \
        == share_nothing["main_diff_section_beyond20"], (
            len(share_nothing["main_diff_2134"]),
            share_nothing["main_diff_section_beyond34"],
            share_nothing["main_diff_section_beyond20"])
    assert len(share_nothing["amb_diff_2134"]) \
        + share_nothing["amb_diff_section_beyond34"] \
        == share_nothing["amb_diff_section_beyond20"], (
            len(share_nothing["amb_diff_2134"]),
            share_nothing["amb_diff_section_beyond34"],
            share_nothing["amb_diff_section_beyond20"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + share_nothing["main_diff_section_beyond34"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            share_nothing["main_diff_section_beyond34"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + share_nothing["amb_diff_section_beyond34"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            share_nothing["amb_diff_section_beyond34"])
    # Compiler48: the different-section distance 35..44
    # tier (main 350 / ambiguous 114), enumerated in Lean
    # as shareNothingDiff3544CandidatePairs /
    # ambShareNothingDiff3544CandidatePairs.  The
    # diff_3544 lists plus the beyond44 counts must
    # reproduce the compiler47 beyond34 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_3544"]) \
        + share_nothing["main_diff_section_beyond44"] \
        == share_nothing["main_diff_section_beyond34"], (
            len(share_nothing["main_diff_3544"]),
            share_nothing["main_diff_section_beyond44"],
            share_nothing["main_diff_section_beyond34"])
    assert len(share_nothing["amb_diff_3544"]) \
        + share_nothing["amb_diff_section_beyond44"] \
        == share_nothing["amb_diff_section_beyond34"], (
            len(share_nothing["amb_diff_3544"]),
            share_nothing["amb_diff_section_beyond44"],
            share_nothing["amb_diff_section_beyond34"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + share_nothing["main_diff_section_beyond44"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            share_nothing["main_diff_section_beyond44"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + share_nothing["amb_diff_section_beyond44"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            share_nothing["amb_diff_section_beyond44"])
    # Compiler49: the different-section distance 45..54
    # tier (main 377 / ambiguous 108), enumerated in Lean
    # as shareNothingDiff4554CandidatePairs /
    # ambShareNothingDiff4554CandidatePairs.  The
    # diff_4554 lists plus the beyond54 counts must
    # reproduce the compiler48 beyond44 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_4554"]) \
        + share_nothing["main_diff_section_beyond54"] \
        == share_nothing["main_diff_section_beyond44"], (
            len(share_nothing["main_diff_4554"]),
            share_nothing["main_diff_section_beyond54"],
            share_nothing["main_diff_section_beyond44"])
    assert len(share_nothing["amb_diff_4554"]) \
        + share_nothing["amb_diff_section_beyond54"] \
        == share_nothing["amb_diff_section_beyond44"], (
            len(share_nothing["amb_diff_4554"]),
            share_nothing["amb_diff_section_beyond54"],
            share_nothing["amb_diff_section_beyond44"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + share_nothing["main_diff_section_beyond54"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            share_nothing["main_diff_section_beyond54"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + share_nothing["amb_diff_section_beyond54"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            share_nothing["amb_diff_section_beyond54"])
    # Compiler50: the different-section distance 55..63
    # tier (main 356 / ambiguous 114), enumerated in Lean
    # as shareNothingDiff5563CandidatePairs /
    # ambShareNothingDiff5563CandidatePairs.  The
    # diff_5563 lists plus the beyond63 counts must
    # reproduce the compiler49 beyond54 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_5563"]) \
        + share_nothing["main_diff_section_beyond63"] \
        == share_nothing["main_diff_section_beyond54"], (
            len(share_nothing["main_diff_5563"]),
            share_nothing["main_diff_section_beyond63"],
            share_nothing["main_diff_section_beyond54"])
    assert len(share_nothing["amb_diff_5563"]) \
        + share_nothing["amb_diff_section_beyond63"] \
        == share_nothing["amb_diff_section_beyond54"], (
            len(share_nothing["amb_diff_5563"]),
            share_nothing["amb_diff_section_beyond63"],
            share_nothing["amb_diff_section_beyond54"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + share_nothing["main_diff_section_beyond63"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            share_nothing["main_diff_section_beyond63"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + share_nothing["amb_diff_section_beyond63"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            share_nothing["amb_diff_section_beyond63"])
    # Compiler51: the different-section distance 64..71
    # tier (main 378 / ambiguous 98), enumerated in Lean
    # as shareNothingDiff6471CandidatePairs /
    # ambShareNothingDiff6471CandidatePairs.  The
    # diff_6471 lists plus the beyond71 counts must
    # reproduce the compiler50 beyond63 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_6471"]) \
        + share_nothing["main_diff_section_beyond71"] \
        == share_nothing["main_diff_section_beyond63"], (
            len(share_nothing["main_diff_6471"]),
            share_nothing["main_diff_section_beyond71"],
            share_nothing["main_diff_section_beyond63"])
    assert len(share_nothing["amb_diff_6471"]) \
        + share_nothing["amb_diff_section_beyond71"] \
        == share_nothing["amb_diff_section_beyond63"], (
            len(share_nothing["amb_diff_6471"]),
            share_nothing["amb_diff_section_beyond71"],
            share_nothing["amb_diff_section_beyond63"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + share_nothing["main_diff_section_beyond71"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            share_nothing["main_diff_section_beyond71"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + share_nothing["amb_diff_section_beyond71"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            share_nothing["amb_diff_section_beyond71"])
    # Compiler52: the different-section distance 72..79
    # tier (main 349 / ambiguous 90), enumerated in Lean
    # as shareNothingDiff7279CandidatePairs /
    # ambShareNothingDiff7279CandidatePairs.  The
    # diff_7279 lists plus the beyond79 counts must
    # reproduce the compiler51 beyond71 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_7279"]) \
        + share_nothing["main_diff_section_beyond79"] \
        == share_nothing["main_diff_section_beyond71"], (
            len(share_nothing["main_diff_7279"]),
            share_nothing["main_diff_section_beyond79"],
            share_nothing["main_diff_section_beyond71"])
    assert len(share_nothing["amb_diff_7279"]) \
        + share_nothing["amb_diff_section_beyond79"] \
        == share_nothing["amb_diff_section_beyond71"], (
            len(share_nothing["amb_diff_7279"]),
            share_nothing["amb_diff_section_beyond79"],
            share_nothing["amb_diff_section_beyond71"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + share_nothing["main_diff_section_beyond79"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            share_nothing["main_diff_section_beyond79"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + share_nothing["amb_diff_section_beyond79"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            share_nothing["amb_diff_section_beyond79"])
    # Compiler53: the different-section distance 80..86
    # tier (main 336 / ambiguous 113), enumerated in Lean
    # as shareNothingDiff8086CandidatePairs /
    # ambShareNothingDiff8086CandidatePairs.  The
    # diff_8086 lists plus the beyond86 counts must
    # reproduce the compiler52 beyond79 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_8086"]) \
        + share_nothing["main_diff_section_beyond86"] \
        == share_nothing["main_diff_section_beyond79"], (
            len(share_nothing["main_diff_8086"]),
            share_nothing["main_diff_section_beyond86"],
            share_nothing["main_diff_section_beyond79"])
    assert len(share_nothing["amb_diff_8086"]) \
        + share_nothing["amb_diff_section_beyond86"] \
        == share_nothing["amb_diff_section_beyond79"], (
            len(share_nothing["amb_diff_8086"]),
            share_nothing["amb_diff_section_beyond86"],
            share_nothing["amb_diff_section_beyond79"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + share_nothing["main_diff_section_beyond86"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            share_nothing["main_diff_section_beyond86"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + share_nothing["amb_diff_section_beyond86"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            share_nothing["amb_diff_section_beyond86"])
    # Compiler54: the share-nothing different-section
    # distance 87..95 tier (main 317 / ambiguous 139),
    # enumerated in Lean as
    # shareNothingDiff8795CandidatePairs /
    # ambShareNothingDiff8795CandidatePairs.  The
    # diff_8795 lists plus the beyond95 counts must
    # reproduce the compiler53 beyond86 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_8795"]) \
        + share_nothing["main_diff_section_beyond95"] \
        == share_nothing["main_diff_section_beyond86"], (
            len(share_nothing["main_diff_8795"]),
            share_nothing["main_diff_section_beyond95"],
            share_nothing["main_diff_section_beyond86"])
    assert len(share_nothing["amb_diff_8795"]) \
        + share_nothing["amb_diff_section_beyond95"] \
        == share_nothing["amb_diff_section_beyond86"], (
            len(share_nothing["amb_diff_8795"]),
            share_nothing["amb_diff_section_beyond95"],
            share_nothing["amb_diff_section_beyond86"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + share_nothing["main_diff_section_beyond95"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            share_nothing["main_diff_section_beyond95"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + share_nothing["amb_diff_section_beyond95"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            share_nothing["amb_diff_section_beyond95"])
    # Compiler55: the share-nothing different-section
    # distance 96..104 tier (main 362 / ambiguous 115),
    # enumerated in Lean as
    # shareNothingDiff96104CandidatePairs /
    # ambShareNothingDiff96104CandidatePairs.  The
    # diff_96104 lists plus the beyond104 counts must
    # reproduce the compiler54 beyond95 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_96104"]) \
        + share_nothing["main_diff_section_beyond104"] \
        == share_nothing["main_diff_section_beyond95"], (
            len(share_nothing["main_diff_96104"]),
            share_nothing["main_diff_section_beyond104"],
            share_nothing["main_diff_section_beyond95"])
    assert len(share_nothing["amb_diff_96104"]) \
        + share_nothing["amb_diff_section_beyond104"] \
        == share_nothing["amb_diff_section_beyond95"], (
            len(share_nothing["amb_diff_96104"]),
            share_nothing["amb_diff_section_beyond104"],
            share_nothing["amb_diff_section_beyond95"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + share_nothing["main_diff_section_beyond104"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            share_nothing["main_diff_section_beyond104"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + share_nothing["amb_diff_section_beyond104"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            share_nothing["amb_diff_section_beyond104"])
    # Compiler56: the share-nothing different-section
    # distance 105..112 tier (main 364 / ambiguous 116),
    # enumerated in Lean as
    # shareNothingDiff105112CandidatePairs /
    # ambShareNothingDiff105112CandidatePairs.  The
    # diff_105112 lists plus the beyond112 counts must
    # reproduce the compiler55 beyond104 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_105112"]) \
        + share_nothing["main_diff_section_beyond112"] \
        == share_nothing["main_diff_section_beyond104"], (
            len(share_nothing["main_diff_105112"]),
            share_nothing["main_diff_section_beyond112"],
            share_nothing["main_diff_section_beyond104"])
    assert len(share_nothing["amb_diff_105112"]) \
        + share_nothing["amb_diff_section_beyond112"] \
        == share_nothing["amb_diff_section_beyond104"], (
            len(share_nothing["amb_diff_105112"]),
            share_nothing["amb_diff_section_beyond112"],
            share_nothing["amb_diff_section_beyond104"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + share_nothing["main_diff_section_beyond112"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            share_nothing["main_diff_section_beyond112"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + share_nothing["amb_diff_section_beyond112"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            share_nothing["amb_diff_section_beyond112"])
    # Compiler57: the share-nothing different-section
    # distance 113..121 tier (main 373 / ambiguous 94),
    # enumerated in Lean as
    # shareNothingDiff113121CandidatePairs /
    # ambShareNothingDiff113121CandidatePairs.  The
    # diff_113121 lists plus the beyond121 counts must
    # reproduce the compiler56 beyond112 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_113121"]) \
        + share_nothing["main_diff_section_beyond121"] \
        == share_nothing["main_diff_section_beyond112"], (
            len(share_nothing["main_diff_113121"]),
            share_nothing["main_diff_section_beyond121"],
            share_nothing["main_diff_section_beyond112"])
    assert len(share_nothing["amb_diff_113121"]) \
        + share_nothing["amb_diff_section_beyond121"] \
        == share_nothing["amb_diff_section_beyond112"], (
            len(share_nothing["amb_diff_113121"]),
            share_nothing["amb_diff_section_beyond121"],
            share_nothing["amb_diff_section_beyond112"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + len(share_nothing["main_diff_113121"]) \
        + share_nothing["main_diff_section_beyond121"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            len(share_nothing["main_diff_113121"]),
            share_nothing["main_diff_section_beyond121"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + len(share_nothing["amb_diff_113121"]) \
        + share_nothing["amb_diff_section_beyond121"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            len(share_nothing["amb_diff_113121"]),
            share_nothing["amb_diff_section_beyond121"])
    # Compiler58: the share-nothing different-section
    # distance 122..130 tier (main 357 / ambiguous 103),
    # enumerated in Lean as
    # shareNothingDiff122130CandidatePairs /
    # ambShareNothingDiff122130CandidatePairs.  The
    # diff_122130 lists plus the beyond130 counts must
    # reproduce the compiler57 beyond121 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_122130"]) \
        + share_nothing["main_diff_section_beyond130"] \
        == share_nothing["main_diff_section_beyond121"], (
            len(share_nothing["main_diff_122130"]),
            share_nothing["main_diff_section_beyond130"],
            share_nothing["main_diff_section_beyond121"])
    assert len(share_nothing["amb_diff_122130"]) \
        + share_nothing["amb_diff_section_beyond130"] \
        == share_nothing["amb_diff_section_beyond121"], (
            len(share_nothing["amb_diff_122130"]),
            share_nothing["amb_diff_section_beyond130"],
            share_nothing["amb_diff_section_beyond121"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + len(share_nothing["main_diff_113121"]) \
        + len(share_nothing["main_diff_122130"]) \
        + share_nothing["main_diff_section_beyond130"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            len(share_nothing["main_diff_113121"]),
            len(share_nothing["main_diff_122130"]),
            share_nothing["main_diff_section_beyond130"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + len(share_nothing["amb_diff_113121"]) \
        + len(share_nothing["amb_diff_122130"]) \
        + share_nothing["amb_diff_section_beyond130"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            len(share_nothing["amb_diff_113121"]),
            len(share_nothing["amb_diff_122130"]),
            share_nothing["amb_diff_section_beyond130"])
    # Compiler59: the share-nothing different-section
    # distance 131..139 tier (main 369 / ambiguous 113),
    # enumerated in Lean as
    # shareNothingDiff131139CandidatePairs /
    # ambShareNothingDiff131139CandidatePairs.  The
    # diff_131139 lists plus the beyond139 counts must
    # reproduce the compiler58 beyond130 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_131139"]) \
        + share_nothing["main_diff_section_beyond139"] \
        == share_nothing["main_diff_section_beyond130"], (
            len(share_nothing["main_diff_131139"]),
            share_nothing["main_diff_section_beyond139"],
            share_nothing["main_diff_section_beyond130"])
    assert len(share_nothing["amb_diff_131139"]) \
        + share_nothing["amb_diff_section_beyond139"] \
        == share_nothing["amb_diff_section_beyond130"], (
            len(share_nothing["amb_diff_131139"]),
            share_nothing["amb_diff_section_beyond139"],
            share_nothing["amb_diff_section_beyond130"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + len(share_nothing["main_diff_113121"]) \
        + len(share_nothing["main_diff_122130"]) \
        + len(share_nothing["main_diff_131139"]) \
        + share_nothing["main_diff_section_beyond139"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            len(share_nothing["main_diff_113121"]),
            len(share_nothing["main_diff_122130"]),
            len(share_nothing["main_diff_131139"]),
            share_nothing["main_diff_section_beyond139"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + len(share_nothing["amb_diff_113121"]) \
        + len(share_nothing["amb_diff_122130"]) \
        + len(share_nothing["amb_diff_131139"]) \
        + share_nothing["amb_diff_section_beyond139"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            len(share_nothing["amb_diff_113121"]),
            len(share_nothing["amb_diff_122130"]),
            len(share_nothing["amb_diff_131139"]),
            share_nothing["amb_diff_section_beyond139"])
    # Compiler62: the share-nothing different-section
    # distance 140..151 tier (main 376 / ambiguous 83),
    # enumerated in Lean as
    # shareNothingDiff140151CandidatePairs /
    # ambShareNothingDiff140151CandidatePairs.  The
    # diff_140151 lists plus the beyond151 counts must
    # reproduce the compiler59 beyond130 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_140151"]) \
        + share_nothing["main_diff_section_beyond151"] \
        == share_nothing["main_diff_section_beyond139"], (
            len(share_nothing["main_diff_131139"]),
            len(share_nothing["main_diff_140151"]),
            share_nothing["main_diff_section_beyond151"],
            share_nothing["main_diff_section_beyond139"])
    assert len(share_nothing["amb_diff_140151"]) \
        + share_nothing["amb_diff_section_beyond151"] \
        == share_nothing["amb_diff_section_beyond139"], (
            len(share_nothing["amb_diff_131139"]),
            len(share_nothing["amb_diff_140151"]),
            share_nothing["amb_diff_section_beyond151"],
            share_nothing["amb_diff_section_beyond139"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + len(share_nothing["main_diff_113121"]) \
        + len(share_nothing["main_diff_122130"]) \
        + len(share_nothing["main_diff_131139"]) \
        + len(share_nothing["main_diff_140151"]) \
        + share_nothing["main_diff_section_beyond151"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            len(share_nothing["main_diff_113121"]),
            len(share_nothing["main_diff_122130"]),
            len(share_nothing["main_diff_131139"]),
            len(share_nothing["main_diff_140151"]),
            share_nothing["main_diff_section_beyond151"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + len(share_nothing["amb_diff_113121"]) \
        + len(share_nothing["amb_diff_122130"]) \
        + len(share_nothing["amb_diff_131139"]) \
        + len(share_nothing["amb_diff_140151"]) \
        + share_nothing["amb_diff_section_beyond151"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            len(share_nothing["amb_diff_113121"]),
            len(share_nothing["amb_diff_122130"]),
            len(share_nothing["amb_diff_131139"]),
            len(share_nothing["amb_diff_140151"]),
            share_nothing["amb_diff_section_beyond151"])
    # Compiler63: the share-nothing different-section
    # distance 152..161 tier (main 346 / ambiguous 118),
    # enumerated in Lean as
    # shareNothingDiff152161CandidatePairs /
    # ambShareNothingDiff152161CandidatePairs.  The
    # diff_152161 lists plus the beyond161 counts must
    # reproduce the compiler62 beyond151 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_152161"]) \
        + share_nothing["main_diff_section_beyond161"] \
        == share_nothing["main_diff_section_beyond151"], (
            len(share_nothing["main_diff_140151"]),
            len(share_nothing["main_diff_152161"]),
            share_nothing["main_diff_section_beyond161"],
            share_nothing["main_diff_section_beyond151"])
    assert len(share_nothing["amb_diff_152161"]) \
        + share_nothing["amb_diff_section_beyond161"] \
        == share_nothing["amb_diff_section_beyond151"], (
            len(share_nothing["amb_diff_140151"]),
            len(share_nothing["amb_diff_152161"]),
            share_nothing["amb_diff_section_beyond161"],
            share_nothing["amb_diff_section_beyond151"])
    # Compiler64: the share-nothing different-section
    # distance 162..169 tier (main 326 / ambiguous 124),
    # enumerated in Lean as
    # shareNothingDiff162169CandidatePairs /
    # ambShareNothingDiff162169CandidatePairs.  The
    # diff_162169 lists plus the beyond169 counts must
    # reproduce the compiler63 beyond161 residual
    # exactly; fail loudly if a future channel/lexicon
    # change breaks the equivalence.
    assert len(share_nothing["main_diff_162169"]) \
        + share_nothing["main_diff_section_beyond169"] \
        == share_nothing["main_diff_section_beyond161"], (
            len(share_nothing["main_diff_152161"]),
            len(share_nothing["main_diff_162169"]),
            share_nothing["main_diff_section_beyond169"],
            share_nothing["main_diff_section_beyond161"])
    assert len(share_nothing["amb_diff_162169"]) \
        + share_nothing["amb_diff_section_beyond169"] \
        == share_nothing["amb_diff_section_beyond161"], (
            len(share_nothing["amb_diff_152161"]),
            len(share_nothing["amb_diff_162169"]),
            share_nothing["amb_diff_section_beyond169"],
            share_nothing["amb_diff_section_beyond161"])
    assert share_nothing["main_diff_section"] \
        == len(share_nothing["main_diff_near20"]) \
        + len(share_nothing["main_diff_2134"]) \
        + len(share_nothing["main_diff_3544"]) \
        + len(share_nothing["main_diff_4554"]) \
        + len(share_nothing["main_diff_5563"]) \
        + len(share_nothing["main_diff_6471"]) \
        + len(share_nothing["main_diff_7279"]) \
        + len(share_nothing["main_diff_8086"]) \
        + len(share_nothing["main_diff_8795"]) \
        + len(share_nothing["main_diff_96104"]) \
        + len(share_nothing["main_diff_105112"]) \
        + len(share_nothing["main_diff_113121"]) \
        + len(share_nothing["main_diff_122130"]) \
        + len(share_nothing["main_diff_131139"]) \
        + len(share_nothing["main_diff_140151"]) \
        + len(share_nothing["main_diff_152161"]) \
        + len(share_nothing["main_diff_162169"]) \
        + len(share_nothing["main_diff_170176"]) \
        + len(share_nothing["main_diff_177183"]) \
        + share_nothing["main_diff_section_beyond183"], (
            share_nothing["main_diff_section"],
            len(share_nothing["main_diff_near20"]),
            len(share_nothing["main_diff_2134"]),
            len(share_nothing["main_diff_3544"]),
            len(share_nothing["main_diff_4554"]),
            len(share_nothing["main_diff_5563"]),
            len(share_nothing["main_diff_6471"]),
            len(share_nothing["main_diff_7279"]),
            len(share_nothing["main_diff_8086"]),
            len(share_nothing["main_diff_8795"]),
            len(share_nothing["main_diff_96104"]),
            len(share_nothing["main_diff_105112"]),
            len(share_nothing["main_diff_113121"]),
            len(share_nothing["main_diff_122130"]),
            len(share_nothing["main_diff_131139"]),
            len(share_nothing["main_diff_140151"]),
            len(share_nothing["main_diff_152161"]),
            len(share_nothing["main_diff_162169"]),
            len(share_nothing["main_diff_170176"]),
            len(share_nothing["main_diff_177183"]),
            share_nothing["main_diff_section_beyond183"])
    assert share_nothing["amb_diff_section"] \
        == len(share_nothing["amb_diff_near20"]) \
        + len(share_nothing["amb_diff_2134"]) \
        + len(share_nothing["amb_diff_3544"]) \
        + len(share_nothing["amb_diff_4554"]) \
        + len(share_nothing["amb_diff_5563"]) \
        + len(share_nothing["amb_diff_6471"]) \
        + len(share_nothing["amb_diff_7279"]) \
        + len(share_nothing["amb_diff_8086"]) \
        + len(share_nothing["amb_diff_8795"]) \
        + len(share_nothing["amb_diff_96104"]) \
        + len(share_nothing["amb_diff_105112"]) \
        + len(share_nothing["amb_diff_113121"]) \
        + len(share_nothing["amb_diff_122130"]) \
        + len(share_nothing["amb_diff_131139"]) \
        + len(share_nothing["amb_diff_140151"]) \
        + len(share_nothing["amb_diff_152161"]) \
        + len(share_nothing["amb_diff_162169"]) \
        + len(share_nothing["amb_diff_170176"]) \
        + len(share_nothing["amb_diff_177183"]) \
        + share_nothing["amb_diff_section_beyond183"], (
            share_nothing["amb_diff_section"],
            len(share_nothing["amb_diff_near20"]),
            len(share_nothing["amb_diff_2134"]),
            len(share_nothing["amb_diff_3544"]),
            len(share_nothing["amb_diff_4554"]),
            len(share_nothing["amb_diff_5563"]),
            len(share_nothing["amb_diff_6471"]),
            len(share_nothing["amb_diff_7279"]),
            len(share_nothing["amb_diff_8086"]),
            len(share_nothing["amb_diff_8795"]),
            len(share_nothing["amb_diff_96104"]),
            len(share_nothing["amb_diff_105112"]),
            len(share_nothing["amb_diff_113121"]),
            len(share_nothing["amb_diff_122130"]),
            len(share_nothing["amb_diff_131139"]),
            len(share_nothing["amb_diff_140151"]),
            len(share_nothing["amb_diff_152161"]),
            len(share_nothing["amb_diff_162169"]),
            len(share_nothing["amb_diff_170176"]),
            len(share_nothing["amb_diff_177183"]),
            share_nothing["amb_diff_section_beyond183"])
    marked_counts = {name: sum(
        1 for r in marked_amb if r["amb_name"] == name)
        for name, _p in AMB_MARKERS}
    amb_counts = {name: sum(1 for a in amb
                            if a["amb_name"] == name)
                  for name, _p in AMB_MARKERS}
    amb_strong = amb_analysis["strong"]
    amb_pairs_lean = "[" + ", ".join(
        f"({a}, {b})" for a, b, _s, _t in amb_strong) + "]"
    amb_wg_lean = "[" + ", ".join(
        f"({a}, {b})"
        for a, b, _t in amb_analysis["weak_generic_pairs"]) + "]"
    amb_ws_lean = "[" + ", ".join(
        f"({a}, {b})"
        for a, b, _t in amb_analysis["weak_surface_pairs"]) + "]"
    amb_rare_lean = "[" + ", ".join(
        f"({a}, {b})"
        for a, b, _t in amb_analysis["rare_pairs"]) + "]"
    rare_lean = "[" + ", ".join(
        lean_str(t) for t in analysis["rare"]) + "]"
    amb_kind_names_lean = "[" + ", ".join(
        lean_str(n) for n, _p in AMB_MARKERS) + "]"
    amb_rows = []
    for idx, a in enumerate(amb):
        sec = "none" if a["sec_idx"] is None \
            else f"(some {a['sec_idx']})"
        amb_rows.append(
            f"⟨{idx}, {sec}, {a['line']}, {a['amb_kind']}, "
            f"{str(a['historical']).lower()}, "
            f"{str(a['has_cond']).lower()}, {a['actor']}, "
            f"{a['th_emit']}, {a['th_mention']}, "
            f"{lean_str(a['excerpt'])}, {a['subject_mask']}, "
            f"{a['primary_subject']}, {a['cond_mask']}, "
            f"{a['cond_nums']}, "
            f"{a['specific_obj_token_ids']}, "
            f"{a['generic_obj_token_ids']}, "
            f"{a['rare_obj_token_ids']}, "
            f"{a['surface_token_mask']}, "
            f"{a['surface_overflow_token_mask']}, "
            f"{len(a['obj_tokens'])}, "
            f"{a['gated_low_surface_token_mask']}⟩")
    amb_rows_lean = "\n".join(f"  {r}," for r in amb_rows)
    marked_rows = []
    for r in marked_amb:
        sec = "none" if r["sec_idx"] is None \
            else f"(some {r['sec_idx']})"
        marked_rows.append(
            f"⟨{r['idx']}, {sec}, {r['line']}, "
            f"{r['amb_kind']}, {len(r['amb_forms'])}, "
            f"{str(r['historical']).lower()}, "
            f"{r['clause_idxs']}, "
            f"{lean_str(r['excerpt'])}⟩")
    marked_rows_lean = "\n".join(
        f"  {r}," for r in marked_rows)
    n_tokenless = len(analysis["tokenless"])
    n_tokenless_must = sum(
        1 for i in analysis["tokenless"]
        if clauses[i]["modality"] == "must")
    pairs_lean = "[" + ", ".join(
        f"({a}, {b})" for a, b, _t in analysis["pairs"]) + "]"
    generic_pairs_lean = "[" + ", ".join(
        f"({a}, {b})"
        for a, b, _t in analysis["generic_pairs"]) + "]"
    surface_pairs_lean = "[" + ", ".join(
        f"({a}, {b})"
        for a, b, _t in analysis["surface_pairs"]) + "]"
    specific_lean = "[" + ", ".join(
        lean_str(t) for t in analysis["specific"]) + "]"
    generic_lean = "[" + ", ".join(
        lean_str(t) for t in analysis["generic"]) + "]"
    surface_lean = "[" + ", ".join(
        lean_str(t) for t in analysis["surface"]) + "]"
    overflow_lean = "[" + ", ".join(
        lean_str(t)
        for t in analysis["surface_overflow_tokens"]) + "]"
    gated_low_lean = "[" + ", ".join(
        lean_str(t)
        for t in analysis["gated_low_surface_tokens"]) + "]"
    over_id = {t: i for i, t in
               enumerate(analysis["surface_overflow_tokens"])}
    band_mask = sum(1 << over_id[t]
                    for t in analysis["surface_band_tokens"])
    band2_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band2_tokens"])
    band3_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band3_tokens"])
    band4_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band4_tokens"])
    band5_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band5_tokens"])
    band6_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band6_tokens"])
    band7_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_band7_tokens"])
    # Compiler21 adjudicated-extension mask: overflow
    # tokens of df 9..38 plus the two adjudicated words.
    adjudicated_mask = sum(
        1 << over_id[t]
        for t in analysis["surface_adjudicated_tokens"])
    # Residual-shape witness bit: one past the dictionary,
    # i.e. a hypothetical df >= 39 token that is neither
    # adjudicated word.  On the current spec every real
    # overflow token is in the band or adjudicated mask, so
    # no dictionary bit has the residual shape; the
    # synthetic bit keeps the non-vacuity witness honest
    # about the residual definition that remains.
    residual_bit = 1 << len(analysis["surface_overflow_tokens"])
    adjband_bit = 1 << next(
        over_id[t]
        for t in analysis["surface_adjudicated_tokens"]
        if t not in ADJUDICATED_OVERFLOW_TOKENS)
    glyph_bit = 1 << over_id[ADJUDICATED_OVERFLOW_TOKENS[0]]
    case_bit = 1 << over_id[ADJUDICATED_OVERFLOW_TOKENS[1]]

    def adjudicated_breakdown(pairs):
        """Compiler21 extension pairs by adjudicated slice:
        (df 9..38 band, glyph word, case word).  Extension
        pairs have no round-11/12 signal, hence a single
        shared token; classification is exhaustive."""
        band = glyph = case = 0
        for _a, _b, toks in pairs:
            assert len(toks) == 1, toks
            if toks[0] == ADJUDICATED_OVERFLOW_TOKENS[0]:
                glyph += 1
            elif toks[0] == ADJUDICATED_OVERFLOW_TOKENS[1]:
                case += 1
            else:
                assert (SURFACE_BAND_DF_MAX
                        < analysis["sdf"][toks[0]]
                        <= SURFACE_ADJUDICATED_BAND_DF_MAX), toks
                band += 1
        return band, glyph, case

    adj_breakdown = adjudicated_breakdown(
        analysis["overflow_adjudicated_pairs"])
    amb_adj_breakdown = adjudicated_breakdown(
        amb_analysis["overflow_adjudicated_pairs"])
    # Compiler21 chunked pair-list proofs: a single
    # `decide` on the whole subset list (main 2301 pairs)
    # stack-overflows Lean 4.22.0 at the default 8MB stack
    # (measured; 1148 pairs still decides).  The subset
    # pair lists are therefore proved in chunks of at most
    # ~400 pairs, split by left-hand clause/segment, and
    # the _eq theorem concatenates the chunk literals.
    # Chunking changes only the proof form, not the pair
    # set or its order.
    def subset_chunks(left_ids, pairs, target=400):
        import collections as _col
        counts = _col.Counter(a for a, _b, _t in pairs)
        bounds, start, acc = [], 0, 0
        for pos, lid in enumerate(left_ids):
            c = counts.get(lid, 0)
            if acc and acc + c > target:
                bounds.append((start, pos - start))
                start, acc = pos, 0
            acc += c
        bounds.append((start, len(left_ids) - start))
        pos_of = {lid: i for i, lid in enumerate(left_ids)}
        chunks = []
        for start, length in bounds:
            rows = [(a, b) for a, b, _t in pairs
                    if start <= pos_of[a] < start + length]
            chunks.append((start, length, rows))
        assert [p for _s, _l, rows in chunks for p in rows] \
            == [(a, b) for a, b, _t in pairs]
        return chunks

    def subset_block(helper, left_type, left_expr, def_name,
                     flatmap_body, chunks):
        """Lean text: helper def, subset def, append lemma,
        chunk decide theorems, concatenating _eq theorem."""
        def lit(rows):
            return "[" + ", ".join(
                f"({a}, {b})" for a, b in rows) + "]"

        def nest(terms):
            # Lean ++ is left-associative; chunk proofs use
            # explicit right nesting throughout.
            out = terms[-1]
            for t in reversed(terms[:-1]):
                out = f"{t} ++ ({out})"
            return out

        def slice_expr(start, length, last):
            if start == 0 and last:
                return left_expr
            if start == 0:
                return f"({left_expr}.take {length})"
            if last:
                return f"({left_expr}.drop {start})"
            return (f"(({left_expr}.drop {start})"
                    f".take {length})")

        out = [
            f"def {helper} (ms : List {left_type}) :",
            "    List (Nat × Nat) :=",
            f"  ms.flatMap {flatmap_body}",
            "",
            f"def {def_name} : List (Nat × Nat) :=",
            f"  {helper} {left_expr}",
            "",
            f"theorem {helper}_append",
            f"    (xs ys : List {left_type}) :",
            f"    {helper} (xs ++ ys) =",
            f"      {helper} xs ++ {helper} ys :=",
            "  List.flatMap_append",
            "",
        ]
        for i, (start, length, rows) in enumerate(chunks):
            out += [
                "set_option maxRecDepth 8192 in",
                "set_option maxHeartbeats 1600000 in",
                f"theorem {def_name}_chunk{i} :",
                f"    {helper} "
                f"{slice_expr(start, length, i == len(chunks) - 1)} =",
                f"      {lit(rows)} := by",
                "  decide",
                "",
            ]
        # hsplit: l = take a ++ (drop a).take b ++ ... ++
        # drop z, by take_append_drop / drop_drop only.
        if len(chunks) == 1:
            proof = [f"  exact {def_name}_chunk0"]
        else:
            terms = []
            for i, (start, length, _rows) in enumerate(chunks):
                if i == len(chunks) - 1:
                    terms.append(f"l.drop {start}")
                elif start == 0:
                    terms.append(f"l.take {length}")
                else:
                    terms.append(
                        f"(l.drop {start}).take {length}")
            split_stmt = nest(terms)
            # Boundary lemmas h_i : l.drop s = (l.drop s).take
            # len ++ l.drop (s+len), then a calc expanding
            # the tail one chunk at a time via congrArg.
            haves = []
            for i in range(1, len(chunks)):
                start, length, _rows = chunks[i]
                if i == len(chunks) - 1:
                    break
                haves += [
                    f"    have h{i} : l.drop {start} =",
                    f"        (l.drop {start}).take {length}"
                    f" ++ l.drop {start + length} := by",
                    f"      rw [show ({start + length} : Nat)"
                    f" = {start} + {length} from rfl,",
                    "        ← List.drop_drop]",
                    "      exact (List.take_append_drop"
                    " _ _).symm",
                ]
            calc = [f"    calc l = l.take {chunks[0][1]}"
                    f" ++ l.drop {chunks[0][1]} :=",
                    "          (List.take_append_drop _ _).symm"]
            done = [f"l.take {chunks[0][1]}"]
            for i in range(1, len(chunks)):
                start, length, _rows = chunks[i]
                if i == len(chunks) - 1:
                    break
                cur_terms = done + [
                    f"(l.drop {start}).take {length}",
                    f"l.drop {start + length}"]
                cur = nest(cur_terms)
                lam_body = nest(done + ["t"])
                calc += [f"      _ = {cur} :=",
                         f"          congrArg"
                         f" (fun t => {lam_body}) h{i}"]
                done.append(
                    f"(l.drop {start}).take {length}")
            if len(chunks) == 2:
                # A single-step calc does not parse as the
                # whole hsplit proof here (the following
                # tactics are read as calc continuation);
                # compiler27 Lean compile caught this in
                # the compiler26 gated-coded block too.
                hsplit_proof = [
                    f"  have hsplit : ∀ l : List {left_type},",
                    f"      l = {split_stmt} :=",
                    "    fun l => (List.take_append_drop"
                    " _ _).symm",
                ]
            else:
                hsplit_proof = [
                    f"  have hsplit : ∀ l : List {left_type},",
                    f"      l = {split_stmt} := by",
                    "    intro l",
                ] + haves + calc
            proof = hsplit_proof + [
                f"  unfold {def_name}",
                "  rw [hsplit " + left_expr + "]",
                f"  simp only [{helper}_append]",
                "  rw [" + ", ".join(
                    f"{def_name}_chunk{i}"
                    for i in range(len(chunks))) + "]",
            ]
        out += [
            "set_option maxRecDepth 8192 in",
            f"theorem {def_name}_eq :",
            f"    {def_name} =",
            "      " + nest([lit(rows)
                             for _s, _l, rows in chunks])
            + " := by",
        ] + proof
        return "\n".join(out)

    main_must_ids = [
        i for i, c in enumerate(clauses)
        if codeless_eligible(c) and c["modality"] == "must"]
    overflow_subset_block = subset_block(
        "overflowSubsetPairsFor", "SClause", "codelessMusts",
        "surfaceOverflowSubsetCandidatePairs",
        "(fun a =>\n"
        "    (codelessMustNots.filter (fun b =>\n"
        "      surfaceOverflowSubsetConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(main_must_ids,
                      analysis["overflow_subset_pairs"]))
    amb_overflow_subset_block = subset_block(
        "ambOverflowSubsetPairsFor", "AClause", "ambClausesS",
        "ambSurfaceOverflowSubsetCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambSurfaceOverflowSubsetConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      amb_analysis["overflow_subset_pairs"]))
    # Compiler24: the gated-obj pair list (841 pairs) is
    # proved with the same chunked form as the overflow
    # subset, split by live must clause, so no single
    # decide carries the whole 325 x 179 filter.
    live_must_ids = [
        i for i, c in enumerate(clauses)
        if not c["mention"] and not c["historical"]
        and c["modality"] == "must"]
    gated_obj_block = subset_block(
        "gatedObjPairsFor", "SClause", "liveMusts",
        "gatedObjCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedObjConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_obj["main_pairs"]))
    # Compiler26: the gated coded-surface pair list
    # (627 pairs) uses the same chunked form, split by
    # live must clause.
    gated_coded_block = subset_block(
        "gatedCodedSurfacePairsFor", "SClause", "liveMusts",
        "gatedCodedSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedCodedSurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_coded["main_pairs"]))
    # Compiler27: the gated band-surface pair lists
    # (main 552 / ambiguous 86) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band_block = subset_block(
        "gatedBandSurfacePairsFor", "SClause", "liveMusts",
        "gatedBandSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBandSurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band["main_pairs"]))
    amb_gated_band_block = subset_block(
        "ambGatedBandSurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBandSurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBandSurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band["amb_pairs"]))
    # Compiler28: the gated band2-surface pair lists
    # (main 552 / ambiguous 91) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band2_block = subset_block(
        "gatedBand2SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand2SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand2SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band2["main_pairs"]))
    amb_gated_band2_block = subset_block(
        "ambGatedBand2SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand2SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand2SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band2["amb_pairs"]))
    # Compiler29: the gated band3-surface pair lists
    # (main 505 / ambiguous 67) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band3_block = subset_block(
        "gatedBand3SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand3SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand3SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band3["main_pairs"]))
    amb_gated_band3_block = subset_block(
        "ambGatedBand3SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand3SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand3SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band3["amb_pairs"]))
    # Compiler30: the gated band4-surface pair lists
    # (main 577 / ambiguous 67) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band4_block = subset_block(
        "gatedBand4SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand4SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand4SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band4["main_pairs"]))
    amb_gated_band4_block = subset_block(
        "ambGatedBand4SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand4SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand4SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band4["amb_pairs"]))
    # Compiler31: the gated band5-surface pair lists
    # (main 432 / ambiguous 17) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band5_block = subset_block(
        "gatedBand5SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand5SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand5SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band5["main_pairs"]))
    amb_gated_band5_block = subset_block(
        "ambGatedBand5SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand5SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand5SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band5["amb_pairs"]))
    # Compiler32: the gated band6-surface pair lists
    # (main 403 / ambiguous 303) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.
    gated_band6_block = subset_block(
        "gatedBand6SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand6SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand6SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band6["main_pairs"]))
    amb_gated_band6_block = subset_block(
        "ambGatedBand6SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand6SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand6SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band6["amb_pairs"]))
    # Compiler33: the gated band6 token-less-surface
    # pair list (main 335, no ambiguous list) uses the
    # same chunked form, split by live must clause.
    # The chunk target is 150, not the default 400:
    # at 335 pairs the default would put the whole
    # liveMusts x liveMustNots filter in a single
    # decide, which OOM-killed the semantic71 Lean
    # compile twice (27m10s and 21m39s, exit 137);
    # chunking changes only the proof form.
    gated_band6_tokenless_block = subset_block(
        "gatedBand6TokenlessSurfacePairsFor", "SClause",
        "liveMusts",
        "gatedBand6TokenlessSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand6TokenlessSurfaceConflictPair"
        " a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band6_tokenless["main_pairs"],
                      target=150))
    # Compiler34: the gated band7-surface pair lists
    # (main 508 / ambiguous 275) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively.  The chunk target is 100,
    # smaller than the compiler33 target of 150: the
    # semantic71 Lean compile OOM-killed twice at
    # compiler33 before the 150 split and did not
    # complete after it, so new decide chunks are kept
    # small; chunking changes only the proof form.
    gated_band7_block = subset_block(
        "gatedBand7SurfacePairsFor", "SClause", "liveMusts",
        "gatedBand7SurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand7SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_band7["main_pairs"],
                      target=100))
    amb_gated_band7_block = subset_block(
        "ambGatedBand7SurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedBand7SurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedBand7SurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_band7["amb_pairs"],
                      target=100))
    # Compiler35: the gated band7 must-token-less
    # surface pair list (main 539, no ambiguous list)
    # uses the same chunked form, split by live must
    # clause, chunk target 100 as in compiler34 (the
    # semantic71 Lean compile did not complete within
    # 25 minutes at compiler34, so new decide chunks
    # are kept small; chunking changes only the proof
    # form).
    gated_band7_must_tokenless_block = subset_block(
        "gatedBand7MustTokenlessSurfacePairsFor",
        "SClause", "liveMusts",
        "gatedBand7MustTokenlessSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand7MustTokenlessSurfaceConflictPair"
        " a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            gated_band7_must_tokenless["main_pairs"],
            target=100))
    # Compiler36: the gated band7 coded-must-only
    # surface pair list (main 475, no ambiguous list)
    # uses the same chunked form, split by live must
    # clause, chunk target 100 as in compiler34/35
    # (the semantic71 Lean compile did not complete
    # within 600 seconds at compiler35, so new decide
    # chunks are kept small; chunking changes only
    # the proof form).
    gated_band7_must_coded_only_block = subset_block(
        "gatedBand7MustCodedOnlySurfacePairsFor",
        "SClause", "liveMusts",
        "gatedBand7MustCodedOnlySurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand7MustCodedOnlySurfaceConflictPair"
        " a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            gated_band7_must_coded_only["main_pairs"],
            target=100))
    # Compiler37: the gated band7 mustNot-coded
    # surface pair list (main 540, no ambiguous list)
    # uses the same chunked form, split by live must
    # clause, chunk target 100 as in compiler34/35/36
    # (the semantic71 Lean compile did not complete
    # within 600 seconds at compiler35 and was not
    # re-attempted at compiler36, so new decide
    # chunks are kept small; chunking changes only
    # the proof form).
    gated_band7_mustnot_coded_block = subset_block(
        "gatedBand7MustNotCodedSurfacePairsFor",
        "SClause", "liveMusts",
        "gatedBand7MustNotCodedSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedBand7MustNotCodedSurfaceConflictPair"
        " a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            gated_band7_mustnot_coded["main_pairs"],
            target=100))
    # Compiler38: the eligible-df 0..1 layer pair lists
    # (main 721 / ambiguous 99) use the same chunked
    # form, split by live must clause / ambiguous
    # segment respectively, chunk target 100 as in
    # compiler34-37 (the semantic71 Lean compile did not
    # complete within 240 seconds at compiler37, so new
    # decide chunks are kept small; chunking changes
    # only the proof form).
    gated_low_block = subset_block(
        "gatedLowSurfacePairsFor", "SClause", "liveMusts",
        "gatedLowSurfaceCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      gatedLowSurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      gated_low["main_pairs"],
                      target=100))
    amb_gated_low_block = subset_block(
        "ambGatedLowSurfacePairsFor", "AClause",
        "ambClausesS",
        "ambGatedLowSurfaceCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambGatedLowSurfaceConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(list(range(len(amb))),
                      gated_low["amb_pairs"],
                      target=100))
    # Compiler39: the thEmit-sharing pair list (main 28,
    # no ambiguous list) uses the same chunked form,
    # split by live must clause.  The chunk target is
    # 10, far below the compiler34-38 target of 100:
    # the slice is small, and keeping each decide chunk
    # small is the compiler39 retry condition for the
    # semantic71 Lean compile, which timed out at 240
    # seconds at compiler37/38; chunking changes only
    # the proof form.
    th_emit_block = subset_block(
        "thEmitPairsFor", "SClause", "liveMusts",
        "thEmitCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      thEmitConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(live_must_ids,
                      th_emit["main_pairs"],
                      target=10))
    # Compiler40: the share-nothing near pair lists
    # (main 194 / ambiguous 53) and same-line pair
    # lists (main 87 / ambiguous 23) use the same
    # chunked form, split by live must clause /
    # ambiguous segment respectively.  The chunk target
    # is 25, between the compiler39 target of 10 and
    # the compiler34-38 target of 100: the semantic71
    # Lean compile timed out at 360 seconds at
    # compiler39, so new decide chunks stay small;
    # chunking changes only the proof form.
    share_nothing_near_block = subset_block(
        "shareNothingNearPairsFor", "SClause", "liveMusts",
        "shareNothingNearCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingNearConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_near"]],
            target=25))
    amb_share_nothing_near_block = subset_block(
        "ambShareNothingNearPairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingNearCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingNearConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_near"]],
            target=25))
    share_nothing_same_line_block = subset_block(
        "shareNothingSameLinePairsFor", "SClause",
        "liveMusts",
        "shareNothingSameLineCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingSameLineConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_same_line"]],
            target=25))
    amb_share_nothing_same_line_block = subset_block(
        "ambShareNothingSameLinePairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingSameLineCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingSameLineConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_same_line"]],
            target=25))
    # Compiler41: the share-nothing distance 3..6 pair
    # lists (main 307 / ambiguous 87) use the same
    # chunked form, split by live must clause /
    # ambiguous segment respectively, chunk target 25
    # as in compiler40 (the semantic71 Lean compile
    # timed out at 180 seconds at compiler40, so new
    # decide chunks stay small; chunking changes only
    # the proof form).
    share_nothing_mid_block = subset_block(
        "shareNothingDist36PairsFor", "SClause",
        "liveMusts",
        "shareNothingDist36CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDist36ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_mid"]],
            target=25))
    amb_share_nothing_mid_block = subset_block(
        "ambShareNothingDist36PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDist36CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDist36ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_mid"]],
            target=25))
    # Compiler42: the share-nothing distance 7..20 pair
    # lists (main 318 / ambiguous 79) use the same
    # chunked form, split by live must clause /
    # ambiguous segment respectively, chunk target 25
    # as in compiler40/41 (the semantic71 Lean compile
    # timed out at 180 seconds at compiler41, so new
    # decide chunks stay small; chunking changes only
    # the proof form).
    share_nothing_far720_block = subset_block(
        "shareNothingDist720PairsFor", "SClause",
        "liveMusts",
        "shareNothingDist720CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDist720ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_far720"]],
            target=25))
    amb_share_nothing_far720_block = subset_block(
        "ambShareNothingDist720PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDist720CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDist720ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_far720"]],
            target=25))
    # Compiler43: the share-nothing distance 21..34
    # pair lists (main 320 / ambiguous 86) use the
    # same chunked form, split by live must clause /
    # ambiguous segment respectively, chunk target 25
    # as in compiler40/41/42 (the semantic71 Lean
    # compile timed out at 180 seconds at compiler42,
    # so new decide chunks stay small; chunking
    # changes only the proof form).
    share_nothing_far2134_block = subset_block(
        "shareNothingDist2134PairsFor", "SClause",
        "liveMusts",
        "shareNothingDist2134CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDist2134ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_far2134"]],
            target=25))
    amb_share_nothing_far2134_block = subset_block(
        "ambShareNothingDist2134PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDist2134CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDist2134ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_far2134"]],
            target=25))
    # Compiler44: the share-nothing distance 35..60
    # pair lists (main 334 / ambiguous 74) use the
    # same chunked form, split by live must clause /
    # ambiguous segment respectively, chunk target 25
    # as in compiler40/41/42/43 (the semantic71 Lean
    # compile timed out at 60 seconds at compiler43,
    # so new decide chunks stay small; chunking
    # changes only the proof form).
    share_nothing_far3560_block = subset_block(
        "shareNothingDist3560PairsFor", "SClause",
        "liveMusts",
        "shareNothingDist3560CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDist3560ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_far3560"]],
            target=25))
    amb_share_nothing_far3560_block = subset_block(
        "ambShareNothingDist3560PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDist3560CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDist3560ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_far3560"]],
            target=25))
    # Compiler45: the share-nothing distance >= 61
    # pair lists (main 253 / ambiguous 12) use the
    # same chunked form, split by live must clause /
    # ambiguous segment respectively, chunk target 25
    # as in compiler40/41/42/43/44 (the semantic71 Lean
    # compile timed out at 60 seconds at compiler44,
    # so new decide chunks stay small; chunking
    # changes only the proof form).
    share_nothing_far61plus_block = subset_block(
        "shareNothingDist61PlusPairsFor", "SClause",
        "liveMusts",
        "shareNothingDist61PlusCandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDist61PlusConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_far61plus"]],
            target=25))
    amb_share_nothing_far61plus_block = subset_block(
        "ambShareNothingDist61PlusPairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDist61PlusCandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDist61PlusConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_far61plus"]],
            target=25))
    # Compiler46: the share-nothing different-section
    # distance 1..20 pair lists (main 386 / ambiguous
    # 74) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40/41/42/43/44/45 (the
    # semantic71 Lean compile timed out at 60 seconds
    # at compiler45, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_near20_block = subset_block(
        "shareNothingDiffNear20PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiffNear20CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiffNear20ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_near20"]],
            target=25))
    amb_share_nothing_diff_near20_block = subset_block(
        "ambShareNothingDiffNear20PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiffNear20CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiffNear20ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_near20"]],
            target=25))
    # Compiler47: the share-nothing different-section
    # distance 21..34 pair lists (main 363 / ambiguous
    # 86) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40/41/42/43/44/45/46 (the
    # semantic71 Lean compile timed out at 90 seconds
    # at compiler46, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_2134_block = subset_block(
        "shareNothingDiff2134PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff2134CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff2134ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_2134"]],
            target=25))
    amb_share_nothing_diff_2134_block = subset_block(
        "ambShareNothingDiff2134PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff2134CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff2134ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_2134"]],
            target=25))
    # Compiler48: the share-nothing different-section
    # distance 35..44 pair lists (main 350 / ambiguous
    # 114) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40/41/42/43/44/45/46/47 (the
    # semantic71 Lean compile timed out at 90 seconds
    # at compiler47, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_3544_block = subset_block(
        "shareNothingDiff3544PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff3544CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff3544ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_3544"]],
            target=25))
    amb_share_nothing_diff_3544_block = subset_block(
        "ambShareNothingDiff3544PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff3544CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff3544ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_3544"]],
            target=25))
    # Compiler49: the share-nothing different-section
    # distance 45..54 pair lists (main 377 / ambiguous
    # 108) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40/41/42/43/44/45/46/47/48
    # (the semantic71 Lean compile timed out at 90
    # seconds at compiler48, so new decide chunks stay
    # small; chunking changes only the proof form).
    share_nothing_diff_4554_block = subset_block(
        "shareNothingDiff4554PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff4554CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff4554ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_4554"]],
            target=25))
    amb_share_nothing_diff_4554_block = subset_block(
        "ambShareNothingDiff4554PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff4554CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff4554ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_4554"]],
            target=25))
    # Compiler50: the share-nothing different-section
    # distance 55..63 pair lists (main 356 / ambiguous
    # 114) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..49 (the semantic71
    # Lean compile timed out at 90 seconds at
    # compiler48/49, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_5563_block = subset_block(
        "shareNothingDiff5563PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff5563CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff5563ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_5563"]],
            target=25))
    amb_share_nothing_diff_5563_block = subset_block(
        "ambShareNothingDiff5563PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff5563CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff5563ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_5563"]],
            target=25))
    # Compiler51: the share-nothing different-section
    # distance 64..71 pair lists (main 378 / ambiguous
    # 98) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..50 (the semantic71
    # Lean compile timed out at 90 seconds at
    # compiler48/49, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_6471_block = subset_block(
        "shareNothingDiff6471PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff6471CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff6471ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_6471"]],
            target=25))
    amb_share_nothing_diff_6471_block = subset_block(
        "ambShareNothingDiff6471PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff6471CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff6471ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_6471"]],
            target=25))
    # Compiler52: the share-nothing different-section
    # distance 72..79 pair lists (main 349 / ambiguous
    # 90) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..51 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler51, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_7279_block = subset_block(
        "shareNothingDiff7279PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff7279CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff7279ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_7279"]],
            target=25))
    amb_share_nothing_diff_7279_block = subset_block(
        "ambShareNothingDiff7279PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff7279CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff7279ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_7279"]],
            target=25))
    # Compiler53: the share-nothing different-section
    # distance 80..86 pair lists (main 336 / ambiguous
    # 113) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..52 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler52, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_8086_block = subset_block(
        "shareNothingDiff8086PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff8086CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff8086ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_8086"]],
            target=25))
    amb_share_nothing_diff_8086_block = subset_block(
        "ambShareNothingDiff8086PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff8086CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff8086ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_8086"]],
            target=25))
    # Compiler54: the share-nothing different-section
    # distance 87..95 pair lists (main 317 / ambiguous
    # 139) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..53 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler53, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_8795_block = subset_block(
        "shareNothingDiff8795PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff8795CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff8795ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_8795"]],
            target=25))
    amb_share_nothing_diff_8795_block = subset_block(
        "ambShareNothingDiff8795PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff8795CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff8795ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_8795"]],
            target=25))
    # Compiler55: the share-nothing different-section
    # distance 96..104 pair lists (main 362 / ambiguous
    # 115) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..54 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler54, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_96104_block = subset_block(
        "shareNothingDiff96104PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff96104CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff96104ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_96104"]],
            target=25))
    amb_share_nothing_diff_96104_block = subset_block(
        "ambShareNothingDiff96104PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff96104CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff96104ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_96104"]],
            target=25))
    # Compiler56: the share-nothing different-section
    # distance 105..112 pair lists (main 364 / ambiguous
    # 116) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..54 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler55, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_105112_block = subset_block(
        "shareNothingDiff105112PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff105112CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff105112ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_105112"]],
            target=25))
    amb_share_nothing_diff_105112_block = subset_block(
        "ambShareNothingDiff105112PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff105112CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff105112ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_105112"]],
            target=25))
    # Compiler57: the share-nothing different-section
    # distance 113..121 pair lists (main 373 / ambiguous
    # 94) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..56 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler56, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_113121_block = subset_block(
        "shareNothingDiff113121PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff113121CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff113121ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_113121"]],
            target=25))
    amb_share_nothing_diff_113121_block = subset_block(
        "ambShareNothingDiff113121PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff113121CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff113121ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_113121"]],
            target=25))
    # Compiler58: the share-nothing different-section
    # distance 122..130 pair lists (main 357 / ambiguous
    # 103) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..57 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler57, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_122130_block = subset_block(
        "shareNothingDiff122130PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff122130CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff122130ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_122130"]],
            target=25))
    amb_share_nothing_diff_122130_block = subset_block(
        "ambShareNothingDiff122130PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff122130CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff122130ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_122130"]],
            target=25))
    # Compiler59: the share-nothing different-section
    # distance 131..139 pair lists (main 369 / ambiguous
    # 113) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..58 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler58, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_131139_block = subset_block(
        "shareNothingDiff131139PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff131139CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff131139ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_131139"]],
            target=25))
    amb_share_nothing_diff_131139_block = subset_block(
        "ambShareNothingDiff131139PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff131139CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff131139ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_131139"]],
            target=25))
    # Compiler62: the share-nothing different-section
    # distance 140..151 pair lists (main 376 / ambiguous
    # 83) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..59 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler59, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_140151_block = subset_block(
        "shareNothingDiff140151PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff140151CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff140151ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_140151"]],
            target=25))
    amb_share_nothing_diff_140151_block = subset_block(
        "ambShareNothingDiff140151PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff140151CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff140151ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_140151"]],
            target=25))
    # Compiler63: the share-nothing different-section
    # distance 152..161 pair lists (main 346 / ambiguous
    # 118) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..62 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler62, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_152161_block = subset_block(
        "shareNothingDiff152161PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff152161CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff152161ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_152161"]],
            target=25))
    amb_share_nothing_diff_152161_block = subset_block(
        "ambShareNothingDiff152161PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff152161CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff152161ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_152161"]],
            target=25))
    # Compiler64: the share-nothing different-section
    # distance 162..169 pair lists (main 326 / ambiguous
    # 124) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..63 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler63, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_162169_block = subset_block(
        "shareNothingDiff162169PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff162169CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff162169ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_162169"]],
            target=25))
    amb_share_nothing_diff_162169_block = subset_block(
        "ambShareNothingDiff162169PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff162169CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff162169ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_162169"]],
            target=25))
    # Compiler65: the share-nothing different-section
    # distance 170..176 pair lists (main 370 / ambiguous
    # 102) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..64 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler64, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_170176_block = subset_block(
        "shareNothingDiff170176PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff170176CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff170176ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_170176"]],
            target=25))
    amb_share_nothing_diff_170176_block = subset_block(
        "ambShareNothingDiff170176PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff170176CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff170176ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_170176"]],
            target=25))
    # Compiler66: the share-nothing different-section
    # distance 177..183 pair lists (main 417 / ambiguous
    # 80) use the same chunked form, split by live must
    # clause / ambiguous segment respectively, chunk
    # target 25 as in compiler40..65 (the semantic71
    # Lean compile timed out at 60 seconds at
    # compiler65, so new decide chunks stay small;
    # chunking changes only the proof form).
    share_nothing_diff_177183_block = subset_block(
        "shareNothingDiff177183PairsFor", "SClause",
        "liveMusts",
        "shareNothingDiff177183CandidatePairs",
        "(fun a =>\n"
        "    (liveMustNots.filter (fun b =>\n"
        "      shareNothingDiff177183ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            live_must_ids,
            [(a, b, [])
             for a, b in share_nothing["main_diff_177183"]],
            target=25))
    amb_share_nothing_diff_177183_block = subset_block(
        "ambShareNothingDiff177183PairsFor", "AClause",
        "ambClausesS",
        "ambShareNothingDiff177183CandidatePairs",
        "(fun a =>\n"
        "    ((if a.ambKind == 0 then ambMainMusts\n"
        "      else ambMainMustNots).filter (fun b =>\n"
        "      ambShareNothingDiff177183ConflictPair a b)).map\n"
        "      (fun b => (a.idx, b.idx)))",
        subset_chunks(
            list(range(len(amb))),
            [(a, b, [])
             for a, b in share_nothing["amb_diff_177183"]],
            target=25))
    subject_names_lean = "[" + ", ".join(
        lean_str(n) for n, _p in SUBJECTS) + "]"
    cond_names_lean = "[" + ", ".join(
        lean_str(n) for n, _p in COND_FACETS) + "]"

    rows = []
    for idx, c in enumerate(clauses):
        sec = "none" if c["sec_idx"] is None \
            else f"(some {c['sec_idx']})"
        rows.append(
            f"⟨{idx}, {sec}, {c['line']}, .{c['modality']}, "
            f"{c['kind']}, {str(c['mention']).lower()}, "
            f"{str(c['historical']).lower()}, "
            f"{str(c['has_cond']).lower()}, {c['actor']}, "
            f"{c['th_emit']}, {c['th_mention']}, "
            f"{lean_str(c['excerpt'])}, {c['subject_mask']}, "
            f"{c['primary_subject']}, {c['cond_mask']}, "
            f"{c['cond_nums']}, "
            f"{c['specific_obj_token_ids']}, "
            f"{c['generic_obj_token_ids']}, "
            f"{c['rare_obj_token_ids']}, "
            f"{c['surface_token_mask']}, "
            f"{c['surface_overflow_token_mask']}, "
            f"{len(c['obj_tokens'])}, "
            f"{c['gated_low_surface_token_mask']}⟩")
    chunk_src = []
    nchunks = (len(rows) + CHUNK - 1) // CHUNK
    for ci in range(nchunks):
        chunk_src.append(
            f"private def clausesSChunk{ci} : List SClause := [")
        for r in rows[ci * CHUNK:(ci + 1) * CHUNK]:
            chunk_src.append(f"  {r},")
        chunk_src.append("]\n")
    joined = " ++ ".join(f"clausesSChunk{ci}"
                          for ci in range(nchunks))
    # Lean candidateThs order: first occurrence in the duty
    # emit-code stream (foldr over clausesS), deduplicated.
    def emit_stream(mod):
        acc = []
        for c in reversed(clauses):
            if (not c["mention"] and not c["historical"]
                    and c["modality"] == mod):
                acc = c["th_emit"] + acc
        return acc
    prohib_stream = emit_stream("mustNot")
    cand_ordered = []
    for th in emit_stream("must"):
        if th in prohib_stream and th not in cand_ordered:
            cand_ordered.append(th)
    assert sorted(cand_ordered) == cand
    cand_lean = "[" + ", ".join(str(x) for x in cand_ordered) + "]"

    src = f"""/- TrueSharp 7.1.0-rc1 semantic clause layer (K08 round 4/6/7/9/10/11,
   draft,
   unfrozen).  GENERATED by ga-lean/extract_semantic71.py from
   spec/truesharp-spec-7.1.0-rc1-draft.md
   (SHA-256 {sha}).
   Do not hand-edit; regenerate instead.  `--check` fails if stale.

   Sentence-segment clauses from the normative body (lines before
   the 7.4 changelog heading at line {changelog_line}): {len(clauses)}
   clauses (must={counts['must']}, mustNot={counts['mustNot']},
   may={counts['may']}, should={counts['should']},
   shouldNot={counts['shouldNot']}; marker kind en={kinds[0]},
   ja-only={kinds[1]}, bilingual-merged={kinds[2]}).
   Mention (1.2 definitions)={n_mention}, historical={n_hist},
   explicit-condition={n_cond}, explicit-actor={n_actor},
   with diagnostic code={n_th}.  Section indices match
   NormativeLaw71.sections71 ({len(sections)} sections).
   Round 6 surface classification: subject-classified={n_subj}
   (multi-hit={n_subj_multi}, unclassified={len(clauses) - n_subj}),
   condition-facet-classified={n_cond_facet},
   with condition-span numerals={n_cond_nums}.  Code-less
   must/mustNot clauses={len(analysis['eligible'])}
   (must={analysis['n_must']}, mustNot={analysis['n_mustnot']});
   specific object tokens (df 2..{SPECIFIC_DF_MAX})=
   {len(analysis['specific'])}; code-less candidate pairs
   sharing a specific token={len(analysis['pairs'])}
   (subject-mask overlap={pair_subj_overlap},
   same-line={pair_same_line}, condition-overlap classes
   both-unconditional/one-unconditional/shared-or-unknown/
   disjoint-facets={pair_classes}).  Round 7: generic tokens
   (df>{SPECIFIC_DF_MAX})={len(analysis['generic'])}; pairs sharing
   only a generic token={gen_class['n']} (distinct must=
   {gen_class['distinct_must']}, distinct mustNot=
   {gen_class['distinct_mustnot']}, same-section=
   {gen_class['same_section']}, same-line={gen_class['same_line']},
   subject-mask overlap={gen_class['subject_overlap']},
   same primary subject={gen_class['primary_same']},
   condition-overlap classes={gen_class['cond_classes']}),
   enumerated as genericCandidatePairs for adjudication
   (reports/round7-k08.md).  Token-less code-less clauses
   (objTokenCount=0)={n_tokenless} (must={n_tokenless_must},
   mustNot={n_tokenless - n_tokenless_must}); specific surface
   tokens (df 2..{SURFACE_DF_MAX}, outside backticks)=
   {len(analysis['surface'])}; surface candidate pairs (at
   least one token-less side, no shared backtick token)=
   {surf_class['n']} (distinct must={surf_class['distinct_must']},
   distinct mustNot={surf_class['distinct_mustnot']},
   same-section={surf_class['same_section']}, same-line=
   {surf_class['same_line']}, subject-mask overlap=
   {surf_class['subject_overlap']}, same primary subject=
   {surf_class['primary_same']}, condition-overlap classes=
   {surf_class['cond_classes']}).  Round 9: the prohibition
   lexicon was widened to the general てはならない/てはならず
   and the continuative 禁止され、 (inflections of existing
   markers; reports/round9-k08.md), and ambiguous deontic
   forms in marker-less segments are inventoried separately
   as ambClausesS={len(amb)} (ambProhib={amb_counts['ambProhib']},
   ambPermit={amb_counts['ambPermit']}, ambDuty={amb_counts['ambDuty']},
   ambShould={amb_counts['ambShould']}; ambiguous forms inside
   already-marked segments={amb_in_marked} are inventoried
   separately in compiler round 39 below, and marker-less
   ambiguous forms inside 1.2={amb_in_mention} stay outside
   this layer).  Ambiguous
   forms are NOT merged into the modality counts above.
   Strong-channel ambiguous candidate pairs (opposite main
   modality, sharing a specific token or a thEmit code)=
   {len(amb_strong)}, enumerated as ambCandidatePairs for
   adjudication.  Round 10: the weak ambiguous channels are
   enumerated as ambWeakGenericCandidatePairs (sharing only
   a generic token={amb_analysis['weak_generic']}) and
   ambWeakSurfaceCandidatePairs (token-less side, sharing
   only a df 2..{SURFACE_DF_MAX} surface token=
   {amb_analysis['weak_surface']}), and the rare-token
   channel as ambRareCandidatePairs (sharing only a rare
   backtick token, eligible df 0..1=
   {amb_analysis['rare']}; rareTokenNames=
   {len(analysis['rare'])} tokens), all for adjudication
   (reports/round10-k08.md).  Specific/generic/rare
   partition every backtick object token, so a pair sharing
   a backtick token or a thEmit code stays in the union of
   the strong/weak-generic/rare channels whatever the df
   does.  The surface channel has no such partition: pairs
   sharing only a df > {SURFACE_DF_MAX} surface token (surface
   overflow) are main=
   {analysis['surface_overflow']} and ambiguous=
   {amb_analysis['surface_overflow']}; a surface pair still
   leaves candidate generation when its shared token
   crosses the df bound.  Round 11 mechanically classifies
   the whole overflow and enumerates its adjudicatable
   signal subset (band: a shared token of df
   {SURFACE_DF_MAX + 1}..{SURFACE_BAND_DF_MAX}; multi: at least two shared
   overflow tokens; line: same spec line; round 12 adds
   section: same spec section) as
   surfaceOverflowSubsetCandidatePairs and
   ambSurfaceOverflowSubsetCandidatePairs, all
   adjudicated (reports/round11-k08.md,
   reports/round12-k04k08.md; compiler round 7 new pairs
   adjudicated in reports/compiler7-k08.md).  Compiler
   rounds 12-20 adjudicated the remaining residual at the
   test layer in exact slices (df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_ADJUDICATED_BAND_DF_MAX} bands
   main={adj_breakdown[0]}/ambiguous={amb_adj_breakdown[0]},
   glyph word main={adj_breakdown[1]}/ambiguous={amb_adj_breakdown[1]},
   case word main={adj_breakdown[2]}/ambiguous={amb_adj_breakdown[2]};
   confirmed contradictions 0 in those slices), and
   compiler round 21 folds them into the generator: the
   subset signal also fires on (adjband) a shared token
   of df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_ADJUDICATED_BAND_DF_MAX} and (adjword) a shared
   glyph/case word token, so the enumerated subset is
   now main={len(analysis['overflow_subset_pairs'])}
   (round-11/12 signal {len(analysis['overflow_signal_pairs'])}
   + adjudicated extension {len(analysis['overflow_adjudicated_pairs'])})
   and ambiguous={len(amb_analysis['overflow_subset_pairs'])}
   (signal {len(amb_analysis['overflow_signal_pairs'])}
   + extension {len(amb_analysis['overflow_adjudicated_pairs'])}).
   The remaining overflow pairs (main=
   {len(analysis['overflow_residual_pairs'])}, ambiguous=
   {len(amb_analysis['overflow_residual_pairs'])}; a single
   shared token of df >= {SURFACE_ADJUDICATED_BAND_DF_MAX + 1} that is neither
   adjudicated word, different lines and different
   sections) are an UNADJUDICATED residual, counted not
   enumerated.  The residual is empty on the current spec
   only because the adjudicated slices partition it; the
   definition remains, so a future df >= {SURFACE_ADJUDICATED_BAND_DF_MAX + 1}
   non-word token re-enters the residual instead of being
   silently absorbed.  The subset boundary is still
   df-dependent (band-only pairs leave the band tier at
   df {SURFACE_BAND_DF_MAX} -> {SURFACE_BAND_DF_MAX + 1} into adjband, adjband pairs
   leave the subset at df {SURFACE_ADJUDICATED_BAND_DF_MAX} -> {SURFACE_ADJUDICATED_BAND_DF_MAX + 1} into the
   residual; the word slices have no df boundary).
   Boundary-dependent pairs (every shared token at the df
   boundary) are main specific/generic/surface=
   {analysis['boundary']['specific']}/
   {analysis['boundary']['generic']}/
   {analysis['boundary']['surface']} and ambiguous
   strong/weak-generic/weak-surface=
   {amb_analysis['boundary']['strong']}/
   {amb_analysis['boundary']['weak_generic']}/
   {amb_analysis['boundary']['weak_surface']}.  Compiler
   round 22 partitions the whole opposite-modality pair
   universes (main must x mustNot=
   {outside['main_universe']}, ambiguous x opposite=
   {outside['amb_universe']}) into the enumerated channels
   (main={outside['main_partition'].get('channel', 0)},
   ambiguous={outside['amb_partition'].get('channel', 0)}),
   thEmit-sharing pairs outside them
   (main={outside['main_partition'].get('th_emit', 0)},
   ambiguous={outside['amb_partition'].get('th_emit', 0)}),
   gated shared-backtick-token pairs
   (main={outside['main_partition'].get('gated_shared_obj', 0)},
   ambiguous={outside['amb_partition'].get('gated_shared_obj', 0)}),
   gated shared-surface-token pairs
   (main={outside['main_partition'].get('gated_shared_surface', 0)},
   ambiguous={outside['amb_partition'].get('gated_shared_surface', 0)}),
   and pairs sharing no surface token, no backtick token
   and no thEmit code, by proximity: same spec line
   (main={len(outside['main_pairs'])},
   ambiguous={len(outside['amb_pairs'])}), same section
   only (main={outside['main_partition'].get('nothing_same_section', 0)},
   ambiguous={outside['amb_partition'].get('nothing_same_section', 0)}),
   different section
   (main={outside['main_partition'].get('nothing_diff_section', 0)},
   ambiguous={outside['amb_partition'].get('nothing_diff_section', 0)}).
   The same-line share-nothing tier is enumerated and
   adjudicated at the Python/test layer in compiler
   round 22 (reports/compiler22-k08.md; confirmed
   contradictions 0 in that slice; membership uses no df
   threshold), and enumerated in Lean in compiler
   round 40 (see below).  Compiler
   round 23 enumerates the next tier in Lean: the slice
   of the gated shared-surface category dropped by the
   surface / weak-surface channels only on the token-less
   gate (both sides carry a backtick object token, no
   shared backtick token or thEmit code, a shared
   df 2..{SURFACE_DF_MAX} surface token; main pairs code-less on
   both sides as the main surface channel requires,
   ambiguous pairs as the weak-surface channel requires)
   as gatedSurfaceCandidatePairs (main=
   {len(gated['main_pairs'])}) and
   ambGatedSurfaceCandidatePairs (ambiguous=
   {len(gated['amb_pairs'])}), adjudicated in compiler
   round 23 (reports/compiler23-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent like the surface channel: a
   shared token crossing df {SURFACE_DF_MAX} -> {SURFACE_DF_MAX + 1} moves the
   pair into the gated residual.  Compiler round 24
   enumerates the gated shared-backtick category itself
   as gatedObjCandidatePairs (main=
   {len(gated_obj['main_pairs'])}, ambiguous=
   {len(gated_obj['amb_pairs'])}): live must x mustNot
   sharing a backtick token, no shared thEmit code, at
   least one coded side (both-code-less sharing pairs
   are in the specific/generic channels; the ambiguous
   backtick channels partition every shared token, so
   that side is empty), adjudicated in compiler round
   24 (reports/compiler24-k08.md; confirmed
   contradictions 0 in that slice).  Membership uses
   no df threshold, as specific/generic/rare partition
   every backtick token.  Compiler round 26 enumerates
   the df 2..{SURFACE_DF_MAX} tier of the remaining gated
   shared-surface residual as
   gatedCodedSurfaceCandidatePairs (main=
   {len(gated_coded['main_pairs'])}, ambiguous=
   {len(gated_coded['amb_pairs'])}): live must x mustNot
   sharing a df 2..{SURFACE_DF_MAX} surface token, no shared
   backtick token or thEmit code, at least one coded
   side (a both-code-less pair sharing such a token is
   in the surface channel or the round-23 slice; the
   ambiguous weak-surface channel and round-23 slice
   already partition that tier, so that side is empty),
   adjudicated in compiler round 26
   (reports/compiler26-k08.md; confirmed contradictions
   0 in that slice).  The slice is df-boundary
   dependent like the surface channel: a shared token
   crossing df {SURFACE_DF_MAX} -> {SURFACE_DF_MAX + 1} moves the pair into
   the gated residual.  Compiler round 27 enumerates
   the df {SURFACE_DF_MAX + 1}..{SURFACE_BAND_DF_MAX} band tier of that residual as
   gatedBandSurfaceCandidatePairs (main=
   {len(gated_band['main_pairs'])}) and
   ambGatedBandSurfaceCandidatePairs (ambiguous=
   {len(gated_band['amb_pairs'])}): sharing a df {SURFACE_DF_MAX + 1}..{SURFACE_BAND_DF_MAX} surface
   token, no df 2..{SURFACE_DF_MAX} surface token, backtick token
   or thEmit code, dropped by candidate generation on
   its gates (main: at least one coded side or both
   sides backticked, the both-code-less token-less
   remainder being the overflow channel; ambiguous:
   both sides backticked, the token-less remainder
   being the ambiguous overflow channel whatever the
   clause side's coding), adjudicated in compiler
   round 27 (reports/compiler27-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent at both band edges: a shared
   token crossing df {SURFACE_DF_MAX} -> {SURFACE_DF_MAX + 1} enters it from the
   df 2..{SURFACE_DF_MAX} tier and crossing df {SURFACE_BAND_DF_MAX} -> {SURFACE_BAND_DF_MAX + 1} leaves it
   for the gated residual.  Compiler round 28 enumerates
   the df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_BAND2_DF_MAX} band tier of that residual as
   gatedBand2SurfaceCandidatePairs (main=
   {len(gated_band2['main_pairs'])}) and
   ambGatedBand2SurfaceCandidatePairs (ambiguous=
   {len(gated_band2['amb_pairs'])}): sharing a df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_BAND2_DF_MAX} surface
   token, no df 2..{SURFACE_BAND_DF_MAX} surface token, backtick token
   or thEmit code, dropped by candidate generation on
   its gates (main: at least one coded side or both
   sides backticked, the both-code-less token-less
   remainder being the overflow channel; ambiguous:
   both sides backticked, the token-less remainder
   being the ambiguous overflow channel whatever the
   clause side's coding), adjudicated in compiler
   round 28 (reports/compiler28-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent at both band edges: a shared
   token crossing df {SURFACE_BAND_DF_MAX} -> {SURFACE_BAND_DF_MAX + 1} enters it from the
   df {SURFACE_DF_MAX + 1}..{SURFACE_BAND_DF_MAX} tier and crossing df {SURFACE_BAND2_DF_MAX} -> {SURFACE_BAND2_DF_MAX + 1} leaves it
   for the gated residual.  Compiler round 29 enumerates
   the df {SURFACE_BAND2_DF_MAX + 1}..{SURFACE_BAND3_DF_MAX} band tier of that residual as
   gatedBand3SurfaceCandidatePairs (main=
   {len(gated_band3['main_pairs'])}) and
   ambGatedBand3SurfaceCandidatePairs (ambiguous=
   {len(gated_band3['amb_pairs'])}): sharing a df {SURFACE_BAND2_DF_MAX + 1}..{SURFACE_BAND3_DF_MAX} surface
   token, no df 2..{SURFACE_BAND2_DF_MAX} surface token, backtick token
   or thEmit code, dropped by candidate generation on
   its gates (main: at least one coded side or both
   sides backticked, the both-code-less token-less
   remainder being the overflow channel; ambiguous:
   both sides backticked, the token-less remainder
   being the ambiguous overflow channel whatever the
   clause side's coding), adjudicated in compiler
   round 29 (reports/compiler29-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent at both band edges: a shared
   token crossing df {SURFACE_BAND2_DF_MAX} -> {SURFACE_BAND2_DF_MAX + 1} enters it from the
   df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_BAND2_DF_MAX} tier and crossing df {SURFACE_BAND3_DF_MAX} -> {SURFACE_BAND3_DF_MAX + 1} leaves it
   for the gated residual.  Compiler round 30 enumerates
   the df {SURFACE_BAND3_DF_MAX + 1}..{SURFACE_BAND4_DF_MAX} band tier of that residual as
   gatedBand4SurfaceCandidatePairs (main=
   {len(gated_band4['main_pairs'])}) and
   ambGatedBand4SurfaceCandidatePairs (ambiguous=
   {len(gated_band4['amb_pairs'])}): sharing a df {SURFACE_BAND3_DF_MAX + 1}..{SURFACE_BAND4_DF_MAX} surface
   token, no df 2..{SURFACE_BAND3_DF_MAX} surface token, backtick token
   or thEmit code, dropped by candidate generation on
   its gates (main: at least one coded side or both
   sides backticked, the both-code-less token-less
   remainder being the overflow channel; ambiguous:
   both sides backticked, the token-less remainder
   being the ambiguous overflow channel whatever the
   clause side's coding), adjudicated in compiler
   round 30 (reports/compiler30-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent at both band edges: a shared
   token crossing df {SURFACE_BAND3_DF_MAX} -> {SURFACE_BAND3_DF_MAX + 1} enters it from the
   df {SURFACE_BAND3_DF_MAX + 1}..{SURFACE_BAND4_DF_MAX} tier and crossing df {SURFACE_BAND4_DF_MAX} -> {SURFACE_BAND4_DF_MAX + 1} leaves it
   for the gated residual.  Compiler round 31 enumerates
   the df {SURFACE_BAND4_DF_MAX + 1}..{SURFACE_BAND5_DF_MAX} band tier of that residual as
   gatedBand5SurfaceCandidatePairs (main=
   {len(gated_band5['main_pairs'])}) and
   ambGatedBand5SurfaceCandidatePairs (ambiguous=
   {len(gated_band5['amb_pairs'])}): sharing a df {SURFACE_BAND4_DF_MAX + 1}..{SURFACE_BAND5_DF_MAX} surface
   token, no df 2..{SURFACE_BAND4_DF_MAX} surface token, backtick token
   or thEmit code, dropped by candidate generation on
   its gates (main: at least one coded side or both
   sides backticked, the both-code-less token-less
   remainder being the overflow channel; ambiguous:
   both sides backticked, the token-less remainder
   being the ambiguous overflow channel whatever the
   clause side's coding), adjudicated in compiler
   round 31 (reports/compiler31-k08.md; confirmed
   contradictions 0 in that slice).  The slice is
   df-boundary dependent at both band edges: a shared
   token crossing df {SURFACE_BAND4_DF_MAX} -> {SURFACE_BAND4_DF_MAX + 1} enters it from the
   df {SURFACE_BAND3_DF_MAX + 1}..{SURFACE_BAND4_DF_MAX} tier and crossing df {SURFACE_BAND5_DF_MAX} -> {SURFACE_BAND5_DF_MAX + 1} leaves it
   for the gated residual.  Compiler round 32
   enumerates the both-backticked sub-tier of the
   df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} band tier of that residual as
   gatedBand6SurfaceCandidatePairs (main=
   {len(gated_band6['main_pairs'])}) and
   ambGatedBand6SurfaceCandidatePairs (ambiguous=
   {len(gated_band6['amb_pairs'])}): sharing a df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} surface
   token (on the current spec the single token
   K:グリフ, df 54; J:場合, df 68, is the only
   dictionary token above {SURFACE_BAND6_DF_MAX}), no df 2..{SURFACE_BAND5_DF_MAX} surface
   token, backtick token or thEmit code, with BOTH
   sides backticked.  Adjudicated in
   compiler round 32 (reports/compiler32-k08.md;
   confirmed contradictions 0 in that slice).
   Compiler round 33 enumerates the token-less-side
   remainder of the same df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} band tier as
   gatedBand6TokenlessSurfaceCandidatePairs (main=
   {len(gated_band6_tokenless['main_pairs'])}, no
   ambiguous list): sharing a df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} surface
   token, no df 2..{SURFACE_BAND5_DF_MAX} surface
   token, backtick token or thEmit code, with at
   least one token-less side and at least one coded
   side.  The whole df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} band tier
   is main 738 = compiler32 403 + compiler33 335 /
   ambiguous 303 = compiler32 303 + compiler33 0
   (the ambiguous token-less remainder being the
   ambiguous overflow channel, and a both-code-less
   token-less-side main pair being the main overflow
   channel), so the band tier is now complete.  The
   eligible-df 0..1 layer (main 721 / ambiguous 99;
   the Lean rows carry no df 0..1 surface dictionary,
   so that layer needs a representation change, not
   a mask) and the case-word sharing pairs (J:場合,
   df 68) stay in the gated residual.  Adjudicated
   in compiler round 33 (reports/compiler33-k08.md;
   confirmed contradictions 0 in that slice).  Both
   sub-tiers are df-boundary dependent at both band
   edges: a shared token crossing df {SURFACE_BAND5_DF_MAX} -> {SURFACE_BAND5_DF_MAX + 1}
   enters them from the df {SURFACE_BAND4_DF_MAX + 1}..{SURFACE_BAND5_DF_MAX} tier and
   crossing df {SURFACE_BAND6_DF_MAX} -> {SURFACE_BAND6_DF_MAX + 1} leaves them for the
   gated residual.  Compiler round 34 enumerates the
   both-backticked sub-tier of the df > {SURFACE_BAND6_DF_MAX} band
   tier of that residual as
   gatedBand7SurfaceCandidatePairs (main=
   {len(gated_band7['main_pairs'])}) and
   ambGatedBand7SurfaceCandidatePairs (ambiguous=
   {len(gated_band7['amb_pairs'])}): sharing a df > {SURFACE_BAND6_DF_MAX} surface
   token (on the current spec the single token
   J:場合, df 68), no df 2..{SURFACE_BAND6_DF_MAX} surface
   token, backtick token or thEmit code, with BOTH
   sides backticked.  The token-less-side remainder
   of the band (main 1554 / ambiguous 0, every such
   main pair coded on at least one side; the
   ambiguous token-less remainder is the ambiguous
   overflow channel) and the eligible-df 0..1 layer
   (main 721 / ambiguous 99) stay in the gated
   residual.  Adjudicated in compiler round 34
   (reports/compiler34-k08.md; confirmed
   contradictions 0 in that slice).  The sub-tier is
   df-boundary dependent at the lower band edge only:
   a shared token crossing df {SURFACE_BAND6_DF_MAX} -> {SURFACE_BAND6_DF_MAX + 1}
   enters it from the df {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX} tier, and
   the band has no upper edge.  Compiler round 35
   enumerates the must-side token-less sub-tier of
   the token-less-side remainder of the same
   df > {SURFACE_BAND6_DF_MAX} band tier as
   gatedBand7MustTokenlessSurfaceCandidatePairs
   (main=
   {len(gated_band7_must_tokenless['main_pairs'])}, no
   ambiguous list): sharing a df > {SURFACE_BAND6_DF_MAX} surface
   token (on the current spec the single token
   J:場合, df 68), no df 2..{SURFACE_BAND6_DF_MAX} surface
   token, backtick token or thEmit code, with the
   must side token-less and at least one coded side.
   The token-less-side case remainder splits as
   main 1554 = compiler35 539 + must-backticked /
   mustNot-token-less remainder 1015, ambiguous
   0 = 0 + 0 (the ambiguous case-word pairs were
   already exhausted by compiler34, and an ambiguous
   token-less-side pair is the ambiguous overflow
   channel).  The must-backticked /
   mustNot-token-less remainder (main 1015 /
   ambiguous 0) and the eligible-df 0..1 layer
   (main 721 / ambiguous 99) stay in the gated
   residual.  Adjudicated in compiler round 35
   (reports/compiler35-k08.md; confirmed
   contradictions 0 in that slice).  The sub-tier is
   df-boundary dependent at the lower band edge only,
   as in compiler34.  Compiler round 36 enumerates
   the coded-must-only sub-tier of the
   must-backticked / mustNot-token-less remainder of
   the same df > {SURFACE_BAND6_DF_MAX} band tier as
   gatedBand7MustCodedOnlySurfaceCandidatePairs
   (main=
   {len(gated_band7_must_coded_only['main_pairs'])}, no
   ambiguous list): sharing a df > {SURFACE_BAND6_DF_MAX} surface
   token (on the current spec the single token
   J:場合, df 68), no df 2..{SURFACE_BAND6_DF_MAX} surface
   token, backtick token or thEmit code, with the
   must side backticked and coded and the mustNot
   side token-less and code-less.  The
   must-backticked / mustNot-token-less case
   remainder splits as main 1015 = compiler36 475 +
   mustNot-coded remainder 540, ambiguous 0 = 0 + 0
   (the ambiguous case-word pairs were already
   exhausted by compiler34, and an ambiguous
   token-less-side pair is the ambiguous overflow
   channel).  The mustNot-coded remainder (main 540 /
   ambiguous 0) and the eligible-df 0..1 layer
   (main 721 / ambiguous 99) stay in the gated
   residual.  Adjudicated in compiler round 36
   (reports/compiler36-k08.md; confirmed
   contradictions 0 in that slice).  The sub-tier is
   df-boundary dependent at the lower band edge only,
   as in compiler34/35.  Compiler round 37 enumerates
   the mustNot-coded remainder of the
   must-backticked / mustNot-token-less remainder of
   the same df > {SURFACE_BAND6_DF_MAX} band tier as
   gatedBand7MustNotCodedSurfaceCandidatePairs
   (main=
   {len(gated_band7_mustnot_coded['main_pairs'])}, no
   ambiguous list): sharing a df > {SURFACE_BAND6_DF_MAX} surface
   token (on the current spec the single token
   J:場合, df 68), no df 2..{SURFACE_BAND6_DF_MAX} surface
   token, backtick token or thEmit code, with the
   must side backticked and the mustNot side
   token-less and coded.  The
   must-backticked / mustNot-token-less case
   remainder splits as main 1015 = compiler36 475 +
   compiler37 540, ambiguous 0 = 0 + 0, completing
   the df > {SURFACE_BAND6_DF_MAX} band tier at main 2062 =
   compiler34 508 + compiler35 539 + compiler36 475 +
   compiler37 540, ambiguous 275 = 275 + 0 + 0 + 0
   (the ambiguous case-word pairs were already
   exhausted by compiler34, and an ambiguous
   token-less-side pair is the ambiguous overflow
   channel).  Only the eligible-df 0..1 layer
   (main 721 / ambiguous 99) stays in the gated
   residual.  Adjudicated in compiler round 37
   (reports/compiler37-k08.md; confirmed
   contradictions 0 in that slice).  The sub-tier is
   df-boundary dependent at the lower band edge only,
   as in compiler34/35/36.  Compiler round 38
   enumerates the eligible-df 0..1 layer itself as
   gatedLowSurfaceCandidatePairs (main=
   {len(gated_low['main_pairs'])}) and
   ambGatedLowSurfaceCandidatePairs (ambiguous=
   {len(gated_low['amb_pairs'])}): sharing only
   eligible-df 0..1 surface tokens (no df >= 2 surface
   token, backtick token or thEmit code).  This takes
   the representation change the layer was deferred
   for, in bounded form: gatedLowSurfaceTokenNames
   holds only the eligible-df 0..1 surface tokens
   occurring on both sides of an opposite-modality
   pair universe (live must and live mustNot, or an
   ambiguous segment and an opposite live clause;
   {len(gated_low['tokens'])} tokens on the current
   spec, against 1981 eligible-df 0..1 tokens in
   clauses/segments overall), and every
   clause/ambiguous row gains a
   gatedLowSurfaceTokenMask field over it; a shared
   token occurs on both sides by definition, so the
   bounded dictionary loses no shared token.
   Adjudicated in compiler round 38
   (reports/compiler38-k08.md; confirmed
   contradictions 0 in that slice).  Membership is
   df-boundary dependent at the df 1 -> 2 edge, and
   the dictionary is regenerated from the spec.  The
   rest of the gated shared-surface category (main=
   {outside['main_partition'].get('gated_shared_surface', 0) - len(gated['main_pairs']) - len(gated_coded['main_pairs']) - len(gated_band['main_pairs']) - len(gated_band2['main_pairs']) - len(gated_band3['main_pairs']) - len(gated_band4['main_pairs']) - len(gated_band5['main_pairs']) - len(gated_band6['main_pairs']) - len(gated_band6_tokenless['main_pairs']) - len(gated_band7['main_pairs']) - len(gated_band7_must_tokenless['main_pairs']) - len(gated_band7_must_coded_only['main_pairs']) - len(gated_band7_mustnot_coded['main_pairs']) - len(gated_low['main_pairs'])},
   ambiguous=
   {outside['amb_partition'].get('gated_shared_surface', 0) - len(gated['amb_pairs']) - len(gated_coded['amb_pairs']) - len(gated_band['amb_pairs']) - len(gated_band2['amb_pairs']) - len(gated_band3['amb_pairs']) - len(gated_band4['amb_pairs']) - len(gated_band5['amb_pairs']) - len(gated_band6['amb_pairs']) - len(gated_band7['amb_pairs']) - len(gated_low['amb_pairs'])}; the gated category is
   fully partitioned into the enumerated slices above
   on the current spec).  Compiler round 39 enumerates
   the thEmit-sharing category as thEmitCandidatePairs
   (main={len(th_emit['main_pairs'])}, ambiguous=
   {len(th_emit['amb_pairs'])} outside the channels; the
   {len(th_emit['amb_sharing_pairs'])} ambiguous
   thEmit-sharing pairs are already in the strong
   channel) and inventories ambiguous forms inside
   marked segments as markedAmbSegments
   ({len(marked_amb)} segments), adjudicated against
   the co-occurring marked clause(s) of the same
   segment (reports/compiler39-k08.md; confirmed
   contradictions 0 in those slices; the ambiguous
   form is not separately paired against
   opposite-modality clauses elsewhere).  Compiler
   round 40 enumerates the next share-nothing
   proximity tier, same section at line distance
   1..2, as shareNothingNearCandidatePairs (main=
   {len(share_nothing['main_near'])}) and
   ambShareNothingNearCandidatePairs (ambiguous=
   {len(share_nothing['amb_near'])}), adjudicated in
   compiler round 40 (reports/compiler40-k08.md;
   confirmed contradictions 0 in that slice), and
   enumerates the compiler22 same-line tier in Lean
   as shareNothingSameLineCandidatePairs (main=
   {len(share_nothing['main_same_line'])}) and
   ambShareNothingSameLineCandidatePairs (ambiguous=
   {len(share_nothing['amb_same_line'])}): since
   compiler38 the rows jointly detect every shared
   token of an opposite-modality pair
   (specific/generic/rare partition backtick tokens;
   surface/overflow masks cover eligible-df >= 2
   surface tokens; the gatedLow mask covers
   eligible-df 0..1 surface tokens occurring on both
   sides of an opposite-modality universe, and a
   shared token occurs on both sides by definition),
   so the share-nothing predicate needs no
   representation change.  Membership uses no df
   threshold.  Compiler round 41 enumerates the next
   share-nothing proximity tier, same section at line
   distance 3..6, as shareNothingDist36CandidatePairs
   (main=
   {len(share_nothing['main_mid'])}) and
   ambShareNothingDist36CandidatePairs (ambiguous=
   {len(share_nothing['amb_mid'])}), adjudicated in
   compiler round 41 (reports/compiler41-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 42
   enumerates the next share-nothing proximity tier,
   same section at line distance 7..20, as
   shareNothingDist720CandidatePairs (main=
   {len(share_nothing['main_far720'])}) and
   ambShareNothingDist720CandidatePairs (ambiguous=
   {len(share_nothing['amb_far720'])}), adjudicated in
   compiler round 42 (reports/compiler42-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 43
   enumerates the next share-nothing proximity tier,
   same section at line distance 21..34, as
   shareNothingDist2134CandidatePairs (main=
   {len(share_nothing['main_far2134'])}) and
   ambShareNothingDist2134CandidatePairs (ambiguous=
   {len(share_nothing['amb_far2134'])}), adjudicated in
   compiler round 43 (reports/compiler43-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 44
   enumerates the next share-nothing proximity tier,
   same section at line distance 35..60, as
   shareNothingDist3560CandidatePairs (main=
   {len(share_nothing['main_far3560'])}) and
   ambShareNothingDist3560CandidatePairs (ambiguous=
   {len(share_nothing['amb_far3560'])}), adjudicated in
   compiler round 44 (reports/compiler44-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 45
   enumerates the final share-nothing same-section
   proximity tier, same section at line distance
   >= 61, as shareNothingDist61PlusCandidatePairs
   (main=
   {len(share_nothing['main_far61plus'])}) and
   ambShareNothingDist61PlusCandidatePairs (ambiguous=
   {len(share_nothing['amb_far61plus'])}), adjudicated
   in compiler round 45 (reports/compiler45-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold), exhausting the
   share-nothing same-section category.  Compiler round 46
   enumerates the first share-nothing different-section
   proximity tier, different sections at line distance
   1..20, as shareNothingDiffNear20CandidatePairs
   (main=
   {len(share_nothing['main_diff_near20'])}) and
   ambShareNothingDiffNear20CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_near20'])}), adjudicated
   in compiler round 46 (reports/compiler46-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 47
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   21..34, as shareNothingDiff2134CandidatePairs
   (main=
   {len(share_nothing['main_diff_2134'])}) and
   ambShareNothingDiff2134CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_2134'])}), adjudicated
   in compiler round 47 (reports/compiler47-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 48
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   35..44, as shareNothingDiff3544CandidatePairs
   (main=
   {len(share_nothing['main_diff_3544'])}) and
   ambShareNothingDiff3544CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_3544'])}), adjudicated
   in compiler round 48 (reports/compiler48-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 49
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   45..54, as shareNothingDiff4554CandidatePairs
   (main=
   {len(share_nothing['main_diff_4554'])}) and
   ambShareNothingDiff4554CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_4554'])}), adjudicated
   in compiler round 49 (reports/compiler49-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 50
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   55..63, as shareNothingDiff5563CandidatePairs
   (main=
   {len(share_nothing['main_diff_5563'])}) and
   ambShareNothingDiff5563CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_5563'])}), adjudicated
   in compiler round 50 (reports/compiler50-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 51
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   64..71, as shareNothingDiff6471CandidatePairs
   (main=
   {len(share_nothing['main_diff_6471'])}) and
   ambShareNothingDiff6471CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_6471'])}), adjudicated
   in compiler round 51 (reports/compiler51-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 52
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   72..79, as shareNothingDiff7279CandidatePairs
   (main=
   {len(share_nothing['main_diff_7279'])}) and
   ambShareNothingDiff7279CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_7279'])}), adjudicated
   in compiler round 52 (reports/compiler52-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 53
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   80..86, as shareNothingDiff8086CandidatePairs
   (main=
   {len(share_nothing['main_diff_8086'])}) and
   ambShareNothingDiff8086CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_8086'])}), adjudicated
   in compiler round 53 (reports/compiler53-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 54
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   87..95, as shareNothingDiff8795CandidatePairs
   (main=
   {len(share_nothing['main_diff_8795'])}) and
   ambShareNothingDiff8795CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_8795'])}), adjudicated
   in compiler round 54 (reports/compiler54-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 55
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   96..104, as shareNothingDiff96104CandidatePairs
   (main=
   {len(share_nothing['main_diff_96104'])}) and
   ambShareNothingDiff96104CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_96104'])}), adjudicated
   in compiler round 55 (reports/compiler55-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 56
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   105..112, as shareNothingDiff105112CandidatePairs
   (main=
   {len(share_nothing['main_diff_105112'])}) and
   ambShareNothingDiff105112CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_105112'])}), adjudicated
   in compiler round 56 (reports/compiler56-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 57
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   113..121, as shareNothingDiff113121CandidatePairs
   (main=
   {len(share_nothing['main_diff_113121'])}) and
   ambShareNothingDiff113121CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_113121'])}), adjudicated
   in compiler round 57 (reports/compiler57-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 58
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   122..130, as shareNothingDiff122130CandidatePairs
   (main=
   {len(share_nothing['main_diff_122130'])}) and
   ambShareNothingDiff122130CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_122130'])}), adjudicated
   in compiler round 58 (reports/compiler58-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 59
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   131..139, as shareNothingDiff131139CandidatePairs
   (main=
   {len(share_nothing['main_diff_131139'])}) and
   ambShareNothingDiff131139CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_131139'])}), adjudicated
   in compiler round 59 (reports/compiler59-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 62
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   140..151, as shareNothingDiff140151CandidatePairs
   (main=
   {len(share_nothing['main_diff_140151'])}) and
   ambShareNothingDiff140151CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_140151'])}), adjudicated
   in compiler round 62 (reports/compiler62-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 63
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   152..161, as shareNothingDiff152161CandidatePairs
   (main=
   {len(share_nothing['main_diff_152161'])}) and
   ambShareNothingDiff152161CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_152161'])}), adjudicated
   in compiler round 63 (reports/compiler63-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 64
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   162..169, as shareNothingDiff162169CandidatePairs
   (main=
   {len(share_nothing['main_diff_162169'])}) and
   ambShareNothingDiff162169CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_162169'])}), adjudicated
   in compiler round 64 (reports/compiler64-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 65
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   170..176, as shareNothingDiff170176CandidatePairs
   (main=
   {len(share_nothing['main_diff_170176'])}) and
   ambShareNothingDiff170176CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_170176'])}), adjudicated
   in compiler round 65 (reports/compiler65-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Compiler round 66
   enumerates the next share-nothing different-section
   proximity tier, different sections at line distance
   177..183, as shareNothingDiff177183CandidatePairs
   (main=
   {len(share_nothing['main_diff_177183'])}) and
   ambShareNothingDiff177183CandidatePairs (ambiguous=
   {len(share_nothing['amb_diff_177183'])}), adjudicated
   in compiler round 66 (reports/compiler66-k08.md;
   confirmed contradictions 0 in that slice;
   membership uses no df threshold).  Share-nothing
   different-section pairs at line distance >= 184, plain
   marker-less する/とする duties and may/should
   pairings remain an
   UNADJUDICATED residual outside candidate
   generation.
   Mechanical classification groups pairs for
   adjudication; it prunes nothing and decides nothing.
   Subject/condition lexicons and limits are stated in the
   generator docstring; classification is a surface lower
   bound, not a semantic proof.

   The deontic candidate predicate below is a candidate
   generator for human adjudication, NOT a contradiction
   proof: condition-disjoint scopes, priority/suppression and
   anti-substitution rules, and segment-level action-scope
   errors all yield candidates.  Absence of contradiction is
   NOT established.  Marker lexicon and segmentation limits
   are stated in the generator docstring.  No GA/freeze/
   completion claim is made. -/
namespace TrueSharp
namespace NormativeSemantic71

inductive SMod where
  | must
  | mustNot
  | may
  | should
  | shouldNot
  deriving DecidableEq, BEq, Repr

/-- One sentence-segment deontic clause.  `kind`: 0 = English
    marker only, 1 = Japanese marker only, 2 = bilingual pair
    merged into one clause.  `actor`: 0 = implicit, 1 =
    compiler, 2 = implementation, 3 = lexer/parser, 4 = source,
    5 = user (explicit surface form in segment only).
    `thEmit`: diagnostic codes the segment grammatically
    emits/reports/substitutes; `thMention`: other co-occurring
    codes.  `excerpt` is a verbatim substring of the cited
    spec line (capped).  Round 6: `subjectMask`/`primarySubject`
    are surface-lexicon subject classification (bit i =
    subjectNames[i], primary = first priority hit + 1, 0 =
    unclassified); `condMask`/`condNums` classify the explicit
    condition span only (bit i = condFacetNames[i]);
    `specificObjTokens` are indices into specificTokenNames
    (code-less df 2..5 backtick object tokens).  Round 7:
    `genericObjTokens` are indices into
    genericTokenNames (code-less df >5 backtick tokens).
    Round 10: `rareObjTokens` are indices into
    rareTokenNames (every remaining backtick object token,
    code-less df 0..1; specific/generic/rare partition all
    backtick object tokens);
    `surfaceTokenMask` is a bitmask over surfaceTokenNames
    (code-less df 2..5 surface tokens outside backticks,
    kind-prefixed A:/N:/K:/J:; bit i = surfaceTokenNames[i],
    mask form so the pair predicate decides within heartbeat
    limits); round 11 `surfaceOverflowTokenMask` is a
    bitmask over surfaceOverflowTokenNames (code-less
    df > 5 surface tokens; bit i =
    surfaceOverflowTokenNames[i]);
    `objTokenCount` is the number of backtick object tokens
    (0 = token-less clause); compiler38
    `gatedLowSurfaceTokenMask` is a bitmask over
    gatedLowSurfaceTokenNames (eligible-df 0..1 surface
    tokens occurring on both sides of an
    opposite-modality pair universe; bit i =
    gatedLowSurfaceTokenNames[i]). -/
structure SClause where
  idx : Nat
  secIdx : Option Nat
  line : Nat
  modality : SMod
  kind : Nat
  mention : Bool
  historical : Bool
  hasCond : Bool
  actor : Nat
  thEmit : List Nat
  thMention : List Nat
  excerpt : String
  subjectMask : Nat
  primarySubject : Nat
  condMask : Nat
  condNums : List Nat
  specificObjTokens : List Nat
  genericObjTokens : List Nat
  rareObjTokens : List Nat
  surfaceTokenMask : Nat
  surfaceOverflowTokenMask : Nat
  objTokenCount : Nat
  gatedLowSurfaceTokenMask : Nat
  deriving DecidableEq, Repr

/-- Round 6 subject lexicon names, priority order. -/
def subjectNames : List String := {subject_names_lean}

/-- Round 6 condition-facet lexicon names. -/
def condFacetNames : List String := {cond_names_lean}

/-- Round 6 specific object-token dictionary: normalized
    backtick tokens with document frequency 2..{SPECIFIC_DF_MAX} among
    code-less must/mustNot clauses.  Clause
    `specificObjTokens` are indices into this list. -/
def specificTokenNames : List String := {specific_lean}

/-- Round 7 generic object-token dictionary: normalized
    backtick tokens with document frequency > {SPECIFIC_DF_MAX} among
    code-less must/mustNot clauses.  Clause
    `genericObjTokens` are indices into this list. -/
def genericTokenNames : List String := {generic_lean}

/-- Round 10 rare object-token dictionary: every backtick
    object token occurring in any clause or ambiguous
    segment that is neither specific (code-less df 2..5)
    nor generic (code-less df > 5), i.e. code-less df 0..1.
    Specific/generic/rare partition all backtick object
    tokens, so df changes move a backtick-sharing pair
    between channels but never out of their union.  Clause
    `rareObjTokens` are indices into this list. -/
def rareTokenNames : List String := {rare_lean}

/-- Round 7 surface-token dictionary: kind-prefixed surface
    tokens outside backtick spans (A: ASCII identifier,
    N: number, K: katakana run, J: kanji run) with document
    frequency 2..{SURFACE_DF_MAX} among code-less must/mustNot
    clauses.  Clause `surfaceTokenMask` bit i refers to
    this list. -/
def surfaceTokenNames : List String := {surface_lean}

/-- Round 11 surface-overflow token dictionary:
    kind-prefixed surface tokens outside backtick spans
    with document frequency > {SURFACE_DF_MAX} among code-less
    must/mustNot clauses.  Clause
    `surfaceOverflowTokenMask` bit i refers to this list.
    `surfaceBandMask` marks the band tier (df
    {SURFACE_DF_MAX + 1}..{SURFACE_BAND_DF_MAX}) inside it, compiler28
    `surfaceBand2Mask` marks the next band tier (df
    {SURFACE_BAND_DF_MAX + 1}..{SURFACE_BAND2_DF_MAX}) inside it, compiler29
    `surfaceBand3Mask` marks the next band tier (df
    {SURFACE_BAND2_DF_MAX + 1}..{SURFACE_BAND3_DF_MAX}) inside it, compiler30
    `surfaceBand4Mask` marks the next band tier (df
    {SURFACE_BAND3_DF_MAX + 1}..{SURFACE_BAND4_DF_MAX}) inside it, compiler31
    `surfaceBand5Mask` marks the next band tier (df
    {SURFACE_BAND4_DF_MAX + 1}..{SURFACE_BAND5_DF_MAX}) inside it, compiler32
    `surfaceBand6Mask` marks the next band tier (df
    {SURFACE_BAND5_DF_MAX + 1}..{SURFACE_BAND6_DF_MAX}) inside it, compiler34
    `surfaceBand7Mask` marks the next band tier (df
    > {SURFACE_BAND6_DF_MAX}, no upper edge) inside it, and compiler21
    `surfaceAdjudicatedOverflowMask` marks the adjudicated
    extension tier (df {SURFACE_BAND_DF_MAX + 1}..{SURFACE_ADJUDICATED_BAND_DF_MAX} band plus the
    glyph/case word tokens adjudicated in compiler
    rounds 12-20). -/
def surfaceOverflowTokenNames : List String := {overflow_lean}

def surfaceBandMask : Nat := {band_mask}

def surfaceBand2Mask : Nat := {band2_mask}

def surfaceBand3Mask : Nat := {band3_mask}

def surfaceBand4Mask : Nat := {band4_mask}

def surfaceBand5Mask : Nat := {band5_mask}

def surfaceBand6Mask : Nat := {band6_mask}

def surfaceBand7Mask : Nat := {band7_mask}

def surfaceAdjudicatedOverflowMask : Nat := {adjudicated_mask}

/-- Compiler38 gated low surface-token dictionary:
    kind-prefixed surface tokens outside backtick spans
    with eligible document frequency 0..1 among
    code-less must/mustNot clauses that occur on both
    sides of an opposite-modality pair universe (a live
    must and a live mustNot clause, or a non-historical
    ambiguous segment and an opposite live clause).
    Clause/ambiguous `gatedLowSurfaceTokenMask` bit i
    refers to this list.  A token shared by such a pair
    occurs on both sides by definition, so the bounded
    dictionary loses no shared token; eligible-df 0..1
    tokens occurring on one side only can never be
    shared by such a pair and need no bit. -/
def gatedLowSurfaceTokenNames : List String :=
  {gated_low_lean}

""" + "\n".join(chunk_src) + f"""
def clausesS : List SClause :=
  {joined}

theorem clausesS_length : clausesS.length = {len(clauses)} := by
  simp only [clausesS, List.length_append]; rfl

set_option maxRecDepth 8192 in
theorem clausesS_modality_counts :
    (clausesS.filter (fun c => c.modality == .must)).length
      = {counts['must']} ∧
    (clausesS.filter (fun c => c.modality == .mustNot)).length
      = {counts['mustNot']} ∧
    (clausesS.filter (fun c => c.modality == .may)).length
      = {counts['may']} ∧
    (clausesS.filter (fun c => c.modality == .should)).length
      = {counts['should']} ∧
    (clausesS.filter (fun c => c.modality == .shouldNot)).length
      = {counts['shouldNot']} := by
  decide

/-- Emit-role codes of all clauses of one modality, in clause
    order (mentions/historical excluded).  Single fold over the
    table: a per-code `any` scan (300 x 484) does not decide
    within heartbeat limits, this does. -/
def emitCodes (m : SMod) : List Nat :=
  clausesS.foldr (fun c acc =>
    if !c.mention && !c.historical && c.modality == m
    then c.thEmit ++ acc else acc) []

def dedupFirstAux (seen : List Nat) : List Nat → List Nat
  | [] => []
  | x :: xs =>
      if x ∈ seen then dedupFirstAux seen xs
      else x :: dedupFirstAux (x :: seen) xs

def dedupFirst (xs : List Nat) : List Nat := dedupFirstAux [] xs

/-- A diagnostic code is a deontic-conflict *candidate* iff a
    duty clause and a prohibition clause both grammatically
    emit it (mentions and historical statements excluded).
    Candidates require human adjudication of condition scope;
    this predicate alone proves no contradiction and its
    emptiness would prove no absence. -/
def candidateThs : List Nat :=
  dedupFirst ((emitCodes .must).filter
    (fun th => th ∈ emitCodes .mustNot))

set_option maxRecDepth 8192 in
theorem candidateThs_eq : candidateThs = {cand_lean} := by
  decide

/-- Pairwise form of the candidate predicate, for the
    non-vacuity witness below. -/
def conflictPair (a b : SClause) : Bool :=
  !a.mention && !b.mention && !a.historical && !b.historical
    && ((a.modality == .must && b.modality == .mustNot)
        || (a.modality == .mustNot && b.modality == .must))
    && a.thEmit.any (fun th => th ∈ b.thEmit)

private def synthDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [999], [], "",
   0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

private def synthProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [999], [], "",
   0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

/-- Non-vacuity: unlike the rc63 (subject, condKey) check
    (0 duplicate groups, never fired), this predicate fires
    on a planted must/mustNot pair over the same code, and
    does not fire on a same-modality pair. -/
theorem conflictPair_nonvacuous :
    conflictPair synthDuty synthProhib = true ∧
    conflictPair synthDuty synthDuty = false := by
  decide

set_option maxRecDepth 8192 in
theorem subject_classified_count :
    (clausesS.filter (fun c => c.subjectMask != 0)).length
      = {n_subj} := by
  decide

set_option maxRecDepth 8192 in
theorem cond_facet_classified_count :
    (clausesS.filter (fun c => c.condMask != 0)).length
      = {n_cond_facet} := by
  decide

/-- Code-less eligibility (round 6): must/mustNot clause with
    no diagnostic code in either role, mentions and
    historical statements excluded. -/
def codelessEligible (c : SClause) : Bool :=
  (c.modality == .must || c.modality == .mustNot)
    && !c.mention && !c.historical
    && c.thEmit.isEmpty && c.thMention.isEmpty

/-- Ordered code-less candidate predicate: a must clause and
    a mustNot clause, both code-less, sharing a specific
    object token.  Subject/condition masks classify the pair
    for adjudication; they do not prune it.  A candidate is
    not a contradiction, and absence of candidates would not
    prove absence of contradiction (generic-token pairs and
    token-less surface pairs are the separate round-7
    predicates below; marker-less duties remain outside). -/
def codelessConflictPair (a b : SClause) : Bool :=
  codelessEligible a && codelessEligible b
    && a.modality == .must && b.modality == .mustNot
    && a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)

def codelessMusts : List SClause :=
  clausesS.filter (fun c => codelessEligible c
    && c.modality == .must)

def codelessMustNots : List SClause :=
  clausesS.filter (fun c => codelessEligible c
    && c.modality == .mustNot)

/-- Candidate pairs, computed from the pre-filtered lists so
    the inner check is token sharing only; by construction
    this is the list of pairs satisfying
    `codelessConflictPair`.  (Filtering the whole table per
    must clause does not decide within heartbeat limits.) -/
def codelessCandidatePairs : List (Nat × Nat) :=
  codelessMusts.flatMap (fun a =>
    (codelessMustNots.filter (fun b =>
      a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens))).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem codelessCandidatePairs_eq :
    codelessCandidatePairs = {pairs_lean} := by
  decide

/-- Condition-overlap class for adjudication: 0 = both
    unconditional, 1 = one unconditional, 2 = both conditional
    with a shared facet or an unknown (zero) facet mask,
    3 = both conditional with disjoint known facets.  Class 3
    does NOT prove the conditions are disjoint. -/
def condOverlapClass (a b : SClause) : Nat :=
  if !a.hasCond && !b.hasCond then 0
  else if !a.hasCond || !b.hasCond then 1
  else if a.condMask == 0 || b.condMask == 0
      || (a.condMask &&& b.condMask) != 0 then 2
  else 3

private def synthCodelessDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

private def synthCodelessProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, true, 0, [], [], "",
   0, 0, 1, [], [0], [], [], 0, 0, 1, 0⟩

/-- Non-vacuity of the code-less predicate, and of the
    condition-overlap classifier on the same witness. -/
theorem codelessConflictPair_nonvacuous :
    codelessConflictPair synthCodelessDuty
        synthCodelessProhib = true ∧
    codelessConflictPair synthCodelessDuty
        synthCodelessDuty = false ∧
    condOverlapClass synthCodelessDuty
        synthCodelessProhib = 1 := by
  decide

/-- Round 7 generic-token candidate predicate: a code-less
    must clause and a code-less mustNot clause sharing a
    generic backtick token (df > 5) and no specific token.
    Disjoint from `codelessConflictPair` by construction.
    Mechanical classification (mustNot group, shared token,
    condition class, section, subject overlap) groups these
    pairs for adjudication in reports/round7-k08.md; it
    prunes nothing.  A candidate is not a contradiction. -/
def genericConflictPair (a b : SClause) : Bool :=
  codelessEligible a && codelessEligible b
    && a.modality == .must && b.modality == .mustNot
    && a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)

def genericCandidatePairs : List (Nat × Nat) :=
  codelessMusts.flatMap (fun a =>
    (codelessMustNots.filter (fun b =>
      a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
      && !a.specificObjTokens.any
          (fun t => t ∈ b.specificObjTokens))).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem genericCandidatePairs_eq :
    genericCandidatePairs = {generic_pairs_lean} := by
  decide

/-- Round 7 surface-token candidate predicate for token-less
    clauses: a code-less must clause and a code-less mustNot
    clause, at least one side token-less
    (`objTokenCount = 0`), sharing a specific surface token
    (df 2..5 outside backticks) and no specific/generic
    backtick token.  No shared specific/generic token is
    equivalent to no shared backtick token here: a token
    shared by two code-less clauses has df >= 2, hence is
    specific or generic.  Pairs sharing no surface token and
    pairs whose both sides carry unshared backtick tokens
    remain outside candidate generation.  A candidate is not
    a contradiction, and absence of candidates would not
    prove absence of contradiction. -/
def surfaceConflictPair (a b : SClause) : Bool :=
  codelessEligible a && codelessEligible b
    && a.modality == .must && b.modality == .mustNot
    && (a.objTokenCount == 0 || b.objTokenCount == 0)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)

def surfaceCandidatePairs : List (Nat × Nat) :=
  codelessMusts.flatMap (fun a =>
    (codelessMustNots.filter (fun b =>
      (a.objTokenCount == 0 || b.objTokenCount == 0)
      && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
      && !a.specificObjTokens.any
          (fun t => t ∈ b.specificObjTokens)
      && !a.genericObjTokens.any
          (fun t => t ∈ b.genericObjTokens))).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem surfaceCandidatePairs_eq :
    surfaceCandidatePairs = {surface_pairs_lean} := by
  decide

/-- Compiler round 23 gated-surface slice: the pairs
    `surfaceConflictPair` drops only on its token-less
    gate.  A code-less must clause and a code-less
    mustNot clause, BOTH sides carrying a backtick object
    token, sharing a df 2..5 surface token and no
    specific/generic backtick token (equivalently no
    shared backtick token, as for `surfaceConflictPair`).
    Enumerated separately, not merged into the surface
    channel; adjudicated in reports/compiler23-k08.md.
    The rest of the gated shared-surface category stays
    UNADJUDICATED, counted in the header.  A candidate is
    not a contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def gatedSurfaceConflictPair (a b : SClause) : Bool :=
  codelessEligible a && codelessEligible b
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)

def gatedSurfaceCandidatePairs : List (Nat × Nat) :=
  codelessMusts.flatMap (fun a =>
    (codelessMustNots.filter (fun b =>
      gatedSurfaceConflictPair a b)).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem gatedSurfaceCandidatePairs_eq :
    gatedSurfaceCandidatePairs = {gated_pairs_lean} := by
  decide

/-- Compiler round 24 gated shared-backtick slice: the
    gated_shared_obj category of the compiler22 outside
    partition.  A live (non-mention, non-historical)
    must clause and mustNot clause sharing a backtick
    object token (specific, generic or rare dictionary;
    the three partition every backtick token, so
    membership has no df boundary), sharing no thEmit
    code, with at least one coded side (`thEmit` or
    `thMention` non-empty).  The coded-side gate is
    exactly what drops these pairs from candidate
    generation: a both-code-less pair sharing a
    backtick token is in `codelessCandidatePairs` /
    `genericCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category.  The ambiguous
    side of the category is empty by construction (the
    strong / weak-generic / rare ambiguous channels
    partition every shared backtick token), counted in
    the header, so there is no ambiguous list.
    Enumerated separately, not merged into the code-less
    channels; adjudicated in reports/compiler24-k08.md.
    The rest of the outside partition stays
    UNADJUDICATED, counted in the header.  A candidate
    is not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def gatedObjConflictPair (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty)
    && (a.specificObjTokens.any
          (fun t => t ∈ b.specificObjTokens)
        || a.genericObjTokens.any
          (fun t => t ∈ b.genericObjTokens)
        || a.rareObjTokens.any
          (fun t => t ∈ b.rareObjTokens))
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

def liveMusts : List SClause :=
  clausesS.filter (fun c => !c.mention && !c.historical
    && c.modality == .must)

def liveMustNots : List SClause :=
  clausesS.filter (fun c => !c.mention && !c.historical
    && c.modality == .mustNot)

/-- Compiler24 chunked pair-list proof, as for the
    overflow subset below (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_obj_block}

private def synthGatedObjDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

private def synthGatedObjProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [8], "", 0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

/-- Non-vacuity and gate disjointness of the compiler24
    gated-obj predicate: a coded-side pair sharing a
    backtick token fires it and not the code-less
    predicate; the same sharing pair with both sides
    code-less is in the code-less channel and does not
    fire it; sharing a thEmit code moves the pair to
    the th_emit category and does not fire it;
    same-modality pairs do not fire. -/
theorem gated_obj_nonvacuous :
    gatedObjConflictPair synthGatedObjDuty
        synthGatedObjProhib = true ∧
    codelessConflictPair synthGatedObjDuty
        synthGatedObjProhib = false ∧
    gatedObjConflictPair synthCodelessDuty
        synthCodelessProhib = false ∧
    codelessConflictPair synthCodelessDuty
        synthCodelessProhib = true ∧
    gatedObjConflictPair
        {{ synthGatedObjDuty with thEmit := [9] }}
        {{ synthGatedObjProhib with thEmit := [9] }}
      = false ∧
    gatedObjConflictPair synthGatedObjDuty
        synthGatedObjDuty = false := by
  decide

/-- Compiler round 26 gated coded-surface slice: the
    df 2..5 tier of the gated shared-surface residual.
    A live (non-mention, non-historical) must clause and
    mustNot clause sharing a df 2..5 surface token, no
    shared backtick object token (specific, generic or
    rare dictionary) or thEmit code, with at least one
    coded side (`thEmit` or `thMention` non-empty).
    The coded-side gate is exactly what drops these
    pairs from candidate generation: a both-code-less
    pair sharing a df 2..5 surface token is in
    `surfaceCandidatePairs` (token-less side) or
    `gatedSurfaceCandidatePairs` (both sides
    backticked), a pair sharing a backtick token is in
    a backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  The ambiguous side of the tier is empty
    by construction (the weak-surface channel and the
    round-23 ambiguous slice partition it whatever the
    clause side's coding), counted in the header, so
    there is no ambiguous list.  Enumerated separately,
    not merged into the surface channel; adjudicated in
    reports/compiler26-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..5 dictionary token) stays
    UNADJUDICATED, counted in the header.  A candidate
    is not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def gatedCodedSurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler26 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_coded_block}

private def synthGatedCodedSurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 1, 0, 1, 0⟩

private def synthGatedCodedSurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 1, 0, 1, 0⟩

/-- Non-vacuity and gate disjointness of the compiler26
    gated coded-surface predicate: a coded-side pair
    sharing a df 2..5 surface token fires it and not
    the surface or gated-surface predicates; the same
    sharing pair with both sides code-less is in the
    gated-surface slice (both backticked) or the
    surface channel (token-less side) and does not fire
    it; sharing a thEmit code or a rare backtick token
    moves the pair out of the slice; same-modality
    pairs do not fire. -/
theorem gated_coded_surface_nonvacuous :
    gatedCodedSurfaceConflictPair
        synthGatedCodedSurfaceDuty
        synthGatedCodedSurfaceProhib = true ∧
    surfaceConflictPair synthGatedCodedSurfaceDuty
        synthGatedCodedSurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedCodedSurfaceDuty
        synthGatedCodedSurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          thMention := [] }}
        synthGatedCodedSurfaceProhib = false ∧
    gatedSurfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          thMention := [] }}
        synthGatedCodedSurfaceProhib = true ∧
    gatedCodedSurfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        synthGatedCodedSurfaceProhib = false ∧
    surfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        synthGatedCodedSurfaceProhib = true ∧
    gatedCodedSurfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedCodedSurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedCodedSurfaceConflictPair
        {{ synthGatedCodedSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedCodedSurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedCodedSurfaceDuty
        synthGatedCodedSurfaceDuty = false := by
  decide

/-- Compiler round 27 gated band-surface slice: the
    df 6..8 band tier of the gated shared-surface
    residual left by compiler round 26.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 6..8 surface token
    (the band tier inside the overflow mask, marked
    by `surfaceBandMask`), no df 2..5 surface token,
    backtick object token (specific, generic or rare
    dictionary) or thEmit code, with at least one
    coded side (`thEmit` or `thMention` non-empty) or
    both sides backticked.  Those gates are exactly
    what drops these pairs from candidate generation:
    a both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a backtick token is in a backtick channel
    or `gatedObjCandidatePairs`, and thEmit-sharing
    pairs are the separate th_emit category.
    Enumerated separately, not merged into the
    overflow channel; adjudicated in
    reports/compiler27-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..8 dictionary token) stays
    UNADJUDICATED, counted in the header.  A candidate
    is not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def gatedBandSurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty
        || (a.objTokenCount != 0
            && b.objTokenCount != 0))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler27 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band_block}

private def synthGatedBandSurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBandMask, 0, 0⟩

private def synthGatedBandSurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBandMask, 0, 0⟩

/-- Compiler round 28 gated band2-surface slice: the
    df 9..11 band tier of the gated shared-surface
    residual left by compiler round 27.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 9..11 surface token
    (the next band tier inside the overflow mask,
    marked by `surfaceBand2Mask`), no df 2..8 surface
    token, backtick object token (specific, generic
    or rare dictionary) or thEmit code, with at least
    one coded side (`thEmit` or `thMention` non-empty)
    or both sides backticked.  Those gates are exactly
    what drops these pairs from candidate generation:
    a both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 token is in
    `gatedBandSurfaceCandidatePairs`, a pair sharing a
    backtick token is in a backtick channel or
    `gatedObjCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category.  Enumerated
    separately, not merged into the overflow channel;
    adjudicated in reports/compiler28-k08.md.  The
    rest of the gated shared-surface category (now
    exactly the pairs sharing no df 2..11 dictionary
    token) stays UNADJUDICATED, counted in the header.
    A candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand2SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty
        || (a.objTokenCount != 0
            && b.objTokenCount != 0))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler28 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band2_block}

private def synthGatedBand2SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand2Mask, 0, 0⟩

private def synthGatedBand2SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand2Mask, 0, 0⟩

/-- Compiler round 29 gated band3-surface slice: the
    df 12..16 band tier of the gated shared-surface
    residual left by compiler round 28.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 12..16 surface token
    (the next band tier inside the overflow mask,
    marked by `surfaceBand3Mask`), no df 2..11 surface
    token, backtick object token (specific, generic
    or rare dictionary) or thEmit code, with at least
    one coded side (`thEmit` or `thMention` non-empty)
    or both sides backticked.  Those gates are exactly
    what drops these pairs from candidate generation:
    a both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 token is in
    `gatedBandSurfaceCandidatePairs`, a pair sharing a
    df 9..11 token is in
    `gatedBand2SurfaceCandidatePairs`, a pair sharing a
    backtick token is in a backtick channel or
    `gatedObjCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category.  Enumerated
    separately, not merged into the overflow channel;
    adjudicated in reports/compiler29-k08.md.  The
    rest of the gated shared-surface category (now
    exactly the pairs sharing no df 2..16 dictionary
    token) stays UNADJUDICATED, counted in the header.
    A candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand3SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty
        || (a.objTokenCount != 0
            && b.objTokenCount != 0))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler29 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band3_block}

private def synthGatedBand3SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand3Mask, 0, 0⟩

private def synthGatedBand3SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand3Mask, 0, 0⟩

/-- Compiler round 30 gated band4-surface slice: the
    df 17..18 band tier of the gated shared-surface
    residual left by compiler round 29.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 17..18 surface token
    (the next band tier inside the overflow mask,
    marked by `surfaceBand4Mask`), no df 2..16 surface
    token, backtick object token (specific, generic
    or rare dictionary) or thEmit code, with at least
    one coded side (`thEmit` or `thMention` non-empty)
    or both sides backticked.  Those gates are exactly
    what drops these pairs from candidate generation:
    a both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 token is in
    `gatedBandSurfaceCandidatePairs`, a pair sharing a
    df 9..11 token is in
    `gatedBand2SurfaceCandidatePairs`, a pair sharing a
    df 12..16 token is in
    `gatedBand3SurfaceCandidatePairs`, a pair sharing a
    backtick token is in a backtick channel or
    `gatedObjCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category.  Enumerated
    separately, not merged into the overflow channel;
    adjudicated in reports/compiler30-k08.md.  The
    rest of the gated shared-surface category (now
    exactly the pairs sharing no df 2..18 dictionary
    token) stays UNADJUDICATED, counted in the header.
    A candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand4SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty
        || (a.objTokenCount != 0
            && b.objTokenCount != 0))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler30 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band4_block}

private def synthGatedBand4SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand4Mask, 0, 0⟩

private def synthGatedBand4SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand4Mask, 0, 0⟩

/-- Compiler round 31 gated band5-surface slice: the
    df 19..38 band tier of the gated shared-surface
    residual left by compiler round 30.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 19..38 surface token
    (the next band tier inside the overflow mask,
    marked by `surfaceBand5Mask`), no df 2..18 surface
    token, backtick object token (specific, generic
    or rare dictionary) or thEmit code, with at least
    one coded side (`thEmit` or `thMention` non-empty)
    or both sides backticked.  Those gates are exactly
    what drops these pairs from candidate generation:
    a both-code-less pair with a token-less side
    sharing only df > 5 tokens is in the overflow
    channel, a pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 token is in
    `gatedBandSurfaceCandidatePairs`, a pair sharing a
    df 9..11 token is in
    `gatedBand2SurfaceCandidatePairs`, a pair sharing a
    df 12..16 token is in
    `gatedBand3SurfaceCandidatePairs`, a pair sharing a
    df 17..18 token is in
    `gatedBand4SurfaceCandidatePairs`, a pair sharing a
    backtick token is in a backtick channel or
    `gatedObjCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category.  Enumerated
    separately, not merged into the overflow channel;
    adjudicated in reports/compiler31-k08.md.  The
    rest of the gated shared-surface category (now
    exactly the pairs sharing no df 2..38 dictionary
    token) stays UNADJUDICATED, counted in the header.
    A candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand5SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty
        || (a.objTokenCount != 0
            && b.objTokenCount != 0))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler31 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band5_block}

private def synthGatedBand5SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand5Mask, 0, 0⟩

private def synthGatedBand5SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand5Mask, 0, 0⟩

/-- Compiler round 32 gated band6-surface slice: the
    both-backticked sub-tier of the df 39..54 band
    tier of the gated shared-surface residual left by
    compiler round 31 (on the current spec the band
    dictionary is the single token K:グリフ, df 54,
    marked by `surfaceBand6Mask`; J:場合, df 68, is
    the only dictionary token above 54).  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df 39..54 surface token,
    no df 2..38 surface token, backtick object token
    (specific, generic or rare dictionary) or thEmit
    code, with BOTH sides backticked.  The
    token-less-side remainder of the band (main 335)
    is the compiler33 slice
    (`gatedBand6TokenlessSurfaceConflictPair`): a
    both-code-less token-less-side pair sharing only
    df > 5 tokens is in the overflow channel, and a
    coded token-less-side pair is that slice; a pair
    sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 / 9..11 / 12..16 / 17..18 /
    19..38 token is in the corresponding gated band
    slice, a pair sharing a backtick token is in a
    backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler32-k08.md.  The rest of the gated
    shared-surface category (after compiler33,
    exactly the pairs sharing no df 2..54 dictionary
    token) stays UNADJUDICATED, counted in the
    header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand6SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler32 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band6_block}

private def synthGatedBand6SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand6Mask, 1, 0⟩

private def synthGatedBand6SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand6Mask, 1, 0⟩

/-- Compiler round 33 gated band6 token-less-surface
    slice: the token-less-side remainder of the
    df 39..54 band tier of the gated shared-surface
    residual left by compiler round 32 (on the
    current spec the band dictionary is the single
    token K:グリフ, df 54, marked by
    `surfaceBand6Mask`; J:場合, df 68, is the only
    dictionary token above 54).  A live (non-mention,
    non-historical) must clause and mustNot clause
    sharing a df 39..54 surface token, no df 2..38
    surface token, backtick object token (specific,
    generic or rare dictionary) or thEmit code, with
    at least one token-less side and at least one
    coded side (`thEmit` or `thMention` non-empty).
    Together with the compiler32 both-backticked
    sub-tier (`gatedBand6SurfaceConflictPair`) this
    completes the band tier (main 738 = 403 + 335;
    ambiguous 303 = 303 + 0, there being no ambiguous
    list here because an ambiguous token-less-side
    pair is in the ambiguous overflow channel
    whatever the clause side's coding).  A
    both-code-less token-less-side pair sharing only
    df > 5 tokens is in the overflow channel
    (adjudicated there by the adjword signal), a pair
    sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 / 9..11 / 12..16 / 17..18 /
    19..38 token is in the corresponding gated band
    slice, a pair sharing a backtick token is in a
    backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler33-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..54 dictionary token) stays
    UNADJUDICATED, counted in the header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand6TokenlessSurfaceConflictPair
    (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (a.objTokenCount == 0 || b.objTokenCount == 0)
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler33 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause; chunking changes only the proof form). -/
{gated_band6_tokenless_block}

private def synthGatedBand6TokenlessSurfaceDuty :
    SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand6Mask, 0, 0⟩

private def synthGatedBand6TokenlessSurfaceProhib :
    SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand6Mask, 1, 0⟩

/-- Compiler round 34 gated band7-surface slice: the
    both-backticked sub-tier of the df > 54 band
    tier of the gated shared-surface residual left by
    compiler round 33 (on the current spec the band
    dictionary is the single token J:場合, df 68,
    marked by `surfaceBand7Mask`).  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing a df > 54 surface token,
    no df 2..54 surface token, backtick object token
    (specific, generic or rare dictionary) or thEmit
    code, with BOTH sides backticked.  The
    token-less-side remainder of the band (main 1554)
    stays in the gated residual: a both-code-less
    token-less-side pair sharing only df > 5 tokens
    is in the overflow channel, and a coded
    token-less-side pair is that remainder; a pair
    sharing a df 2..5 token is in
    `surfaceCandidatePairs`, `gatedSurfaceCandidatePairs`
    or `gatedCodedSurfaceCandidatePairs`, a pair
    sharing a df 6..8 / 9..11 / 12..16 / 17..18 /
    19..38 / 39..54 token is in the corresponding
    gated band slice, a pair sharing a backtick token
    is in a backtick channel or `gatedObjCandidatePairs`,
    and thEmit-sharing pairs are the separate th_emit
    category.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler34-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..54 dictionary token and not
    both-backticked sharing a df > 54 token) stays
    UNADJUDICATED, counted in the header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand7SurfaceConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand7Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler34 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 100; chunking changes only
    the proof form). -/
{gated_band7_block}

private def synthGatedBand7SurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩

private def synthGatedBand7SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩


/-- Compiler round 35 gated band7 must-token-less
    surface slice: the must-side token-less sub-tier
    of the token-less-side remainder of the df > 54
    band tier of the gated shared-surface residual
    left by compiler round 34 (on the current spec
    the df > 54 band dictionary is the single token
    J:場合, df 68, marked by `surfaceBand7Mask`).  A
    live (non-mention, non-historical) must clause
    and mustNot clause sharing a df > 54 surface
    token, no df 2..54 surface token, backtick
    object token (specific, generic or rare
    dictionary) or thEmit code, with the MUST side
    token-less (`objTokenCount = 0`; the mustNot
    side backticked or token-less) and at least one
    coded side (`thEmit` or `thMention` non-empty).
    The must-backticked / mustNot-token-less
    remainder of the band (main 1015) stays in the
    gated residual: a both-code-less token-less-side
    pair sharing only df > 5 tokens is in the
    overflow channel, a both-backticked pair sharing
    a df > 54 token is the compiler34 slice
    (`gatedBand7SurfaceConflictPair`), a pair sharing
    a df 2..5 token is in `surfaceCandidatePairs`,
    `gatedSurfaceCandidatePairs` or
    `gatedCodedSurfaceCandidatePairs`, a pair sharing
    a df 6..8 / 9..11 / 12..16 / 17..18 / 19..38 /
    39..54 token is in the corresponding gated band
    slice, a pair sharing a backtick token is in a
    backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  There is no ambiguous list: an
    ambiguous token-less-side pair is in the
    ambiguous overflow channel whatever the clause
    side's coding.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler35-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..54 dictionary token and neither
    both-backticked nor must-side token-less sharing
    a df > 54 token) stays UNADJUDICATED, counted in
    the header.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def gatedBand7MustTokenlessSurfaceConflictPair
    (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount == 0
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty
        || !b.thEmit.isEmpty || !b.thMention.isEmpty)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand7Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler35 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 100; chunking changes only
    the proof form). -/
{gated_band7_must_tokenless_block}

private def synthGatedBand7MustTokenlessSurfaceDuty :
    SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 0, 0⟩

private def synthGatedBand7MustTokenlessSurfaceProhib :
    SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩

/-- Compiler round 36 gated band7 coded-must-only
    surface slice: the coded-must-only sub-tier of
    the must-backticked / mustNot-token-less
    remainder of the df > 54 band tier of the gated
    shared-surface residual left by compiler round 35
    (on the current spec the df > 54 band dictionary
    is the single token J:場合, df 68, marked by
    `surfaceBand7Mask`).  A live (non-mention,
    non-historical) must clause and mustNot clause
    sharing a df > 54 surface token, no df 2..54
    surface token, backtick object token (specific,
    generic or rare dictionary) or thEmit code, with
    the MUST side backticked (`objTokenCount != 0`)
    and coded (`thEmit` or `thMention` non-empty)
    and the mustNot side token-less
    (`objTokenCount = 0`) and code-less (`thEmit`
    and `thMention` empty).  The mustNot-coded
    remainder of the band (main 540) stays in the
    gated residual: a both-code-less token-less-side
    pair sharing only df > 5 tokens is in the
    overflow channel, a both-backticked pair sharing
    a df > 54 token is the compiler34 slice
    (`gatedBand7SurfaceConflictPair`), a must-side
    token-less coded pair sharing a df > 54 token is
    the compiler35 slice
    (`gatedBand7MustTokenlessSurfaceConflictPair`), a
    pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`,
    `gatedSurfaceCandidatePairs` or
    `gatedCodedSurfaceCandidatePairs`, a pair sharing
    a df 6..8 / 9..11 / 12..16 / 17..18 / 19..38 /
    39..54 token is in the corresponding gated band
    slice, a pair sharing a backtick token is in a
    backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  There is no ambiguous list: an
    ambiguous token-less-side pair is in the
    ambiguous overflow channel whatever the clause
    side's coding.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler36-k08.md.  The rest of the gated
    shared-surface category (now exactly the pairs
    sharing no df 2..54 dictionary token and neither
    both-backticked, must-side token-less nor
    coded-must-only sharing a df > 54 token) stays
    UNADJUDICATED, counted in the header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def gatedBand7MustCodedOnlySurfaceConflictPair
    (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount != 0 && b.objTokenCount == 0
    && (!a.thEmit.isEmpty || !a.thMention.isEmpty)
    && b.thEmit.isEmpty && b.thMention.isEmpty
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand7Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler36 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 100; chunking changes only
    the proof form). -/
{gated_band7_must_coded_only_block}

private def synthGatedBand7MustCodedOnlySurfaceDuty :
    SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩

private def synthGatedBand7MustCodedOnlySurfaceProhib :
    SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 0, 0⟩


/-- Compiler round 37 gated band7 mustNot-coded
    surface slice: the mustNot-coded remainder of
    the must-backticked / mustNot-token-less
    remainder of the df > 54 band tier of the gated
    shared-surface residual left by compiler round 36
    (on the current spec the df > 54 band dictionary
    is the single token J:場合, df 68, marked by
    `surfaceBand7Mask`).  A live (non-mention,
    non-historical) must clause and mustNot clause
    sharing a df > 54 surface token, no df 2..54
    surface token, backtick object token (specific,
    generic or rare dictionary) or thEmit code, with
    the MUST side backticked (`objTokenCount != 0`;
    coded or code-less) and the mustNot side
    token-less (`objTokenCount = 0`) and coded
    (`thEmit` or `thMention` non-empty).  This
    completes the df > 54 band tier (main 2062 =
    compiler34 508 + compiler35 539 + compiler36 475
    + compiler37 540, ambiguous 275): a
    both-code-less token-less-side pair sharing only
    df > 5 tokens is in the overflow channel, a
    both-backticked pair sharing a df > 54 token is
    the compiler34 slice
    (`gatedBand7SurfaceConflictPair`), a must-side
    token-less coded pair sharing a df > 54 token is
    the compiler35 slice
    (`gatedBand7MustTokenlessSurfaceConflictPair`), a
    coded-must-only must-backticked /
    mustNot-token-less pair sharing a df > 54 token
    is the compiler36 slice
    (`gatedBand7MustCodedOnlySurfaceConflictPair`), a
    pair sharing a df 2..5 token is in
    `surfaceCandidatePairs`,
    `gatedSurfaceCandidatePairs` or
    `gatedCodedSurfaceCandidatePairs`, a pair sharing
    a df 6..8 / 9..11 / 12..16 / 17..18 / 19..38 /
    39..54 token is in the corresponding gated band
    slice, a pair sharing a backtick token is in a
    backtick channel or `gatedObjCandidatePairs`, and
    thEmit-sharing pairs are the separate th_emit
    category.  There is no ambiguous list: an
    ambiguous token-less-side pair is in the
    ambiguous overflow channel whatever the clause
    side's coding.  Enumerated separately, not merged
    into the overflow channel; adjudicated in
    reports/compiler37-k08.md.  The rest of the gated
    shared-surface category (now exactly the
    eligible-df 0..1 layer) stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def gatedBand7MustNotCodedSurfaceConflictPair
    (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.objTokenCount != 0 && b.objTokenCount == 0
    && (!b.thEmit.isEmpty || !b.thMention.isEmpty)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand7Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler37 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 100; chunking changes only
    the proof form). -/
{gated_band7_mustnot_coded_block}

private def synthGatedBand7MustNotCodedSurfaceDuty :
    SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩

private def synthGatedBand7MustNotCodedSurfaceProhib :
    SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 0, 0⟩

/-- Compiler round 38 gated low-surface slice: the
    eligible-df 0..1 layer of the gated shared-surface
    residual left by compiler round 37.  A live
    (non-mention, non-historical) must clause and
    mustNot clause sharing an eligible-df 0..1 surface
    token (marked by `gatedLowSurfaceTokenMask` over
    the bounded dictionary `gatedLowSurfaceTokenNames`:
    df 0..1 tokens occurring on both sides of an
    opposite-modality pair universe, so no shared
    token is lost), sharing no df >= 2 surface token
    (`surfaceTokenMask` df 2..5 and
    `surfaceOverflowTokenMask` df > 5 both disjoint),
    no backtick object token (specific, generic or
    rare dictionary) and no thEmit code.  A pair
    sharing a df 2..5 token is in a surface channel or
    the compiler23/26 slices, a pair sharing a
    df 6..54 or df > 54 token is in a gated band slice
    or an overflow channel, a pair sharing a backtick
    token is in a backtick channel or
    `gatedObjCandidatePairs`, and thEmit-sharing pairs
    are the separate th_emit category, so this is
    exactly the compiler37 gated residual and the gated
    category is then fully partitioned (residual
    main 0 / ambiguous 0 on the current spec).
    Enumerated separately, not merged into the overflow
    channel; adjudicated in reports/compiler38-k08.md.
    Membership is df-boundary dependent at the
    df 1 -> 2 edge.  A candidate is not a
    contradiction, and absence of candidates would not
    prove absence of contradiction. -/
def gatedLowSurfaceConflictPair (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && (a.gatedLowSurfaceTokenMask
          &&& b.gatedLowSurfaceTokenMask) != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler38 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 100; chunking changes only
    the proof form). -/
{gated_low_block}

private def synthGatedLowSurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [],
   [7], "", 0, 0, 0, [], [], [], [], 0, 0, 1, 1⟩

private def synthGatedLowSurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [8], "", 0, 0, 0, [], [], [], [], 0, 0, 0, 1⟩

/-- Compiler round 39 thEmit-sharing slice: the
    th_emit category of the compiler22 outside
    partition.  A live (non-mention, non-historical)
    must clause and mustNot clause sharing a thEmit
    diagnostic code (ordered form of `conflictPair`).
    Both sides carry a code, so no such pair is in a
    code-less channel, and the partition places the
    category before the gated shared-token categories,
    so this is exactly the partition category (main 28
    on the current spec; the ambiguous thEmit-sharing
    pairs are already in `ambCandidatePairs`, so there
    is no ambiguous list).  Enumerated separately, not
    merged into the code-less channels; adjudicated in
    reports/compiler39-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction, and
    absence of candidates would not prove absence of
    contradiction. -/
def thEmitConflictPair (a b : SClause) : Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler39 chunked pair-list proof, as for the
    gated-obj list above (chunks split by live must
    clause, chunk target 10; chunking changes only
    the proof form). -/
{th_emit_block}

/-- Non-vacuity and gate disjointness of the compiler39
    thEmit predicate: a must/mustNot pair sharing a
    thEmit code fires it (and the unordered
    `conflictPair`) and not the gated-obj or gated
    low-surface predicates, which both require no
    shared thEmit code; disjoint codes, a
    mention/historical side or the same modality do
    not fire it. -/
theorem th_emit_nonvacuous :
    thEmitConflictPair synthDuty synthProhib = true ∧
    conflictPair synthDuty synthProhib = true ∧
    gatedObjConflictPair synthDuty synthProhib
      = false ∧
    gatedLowSurfaceConflictPair synthDuty synthProhib
      = false ∧
    thEmitConflictPair synthDuty
        {{ synthProhib with thEmit := [998] }} = false ∧
    thEmitConflictPair
        {{ synthDuty with mention := true }}
        synthProhib = false ∧
    thEmitConflictPair synthDuty
        {{ synthProhib with historical := true }}
      = false ∧
    thEmitConflictPair synthDuty synthDuty = false := by
  decide

/-- Compiler round 40 share-nothing near slice: a live
    (non-mention, non-historical) must clause and
    mustNot clause sharing no surface token (surface,
    overflow and gatedLow masks all disjoint), no
    backtick object token (specific, generic and rare
    dictionaries all disjoint) and no thEmit code, in
    the same section at line distance 1..2.  Since
    compiler38 the three surface masks jointly detect
    every shared surface token of an opposite-modality
    pair (df >= 2 in the surface/overflow masks;
    eligible-df 0..1 in the gatedLow mask, whose
    dictionary holds every such token occurring on
    both sides of an opposite-modality universe, and
    a shared token occurs on both sides by
    definition), and specific/generic/rare partition
    every backtick token, so this is exactly the
    Python shares_no_token proximity tier, splitting
    the compiler22 nothing_same_section category with
    the distance >= 3 remainder.  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler40-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingNearConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (a.line + 1 == b.line || a.line + 2 == b.line
        || b.line + 1 == a.line || b.line + 2 == a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler round 40 Lean enumeration of the
    compiler22 same-line share-nothing tier
    (adjudicated there): as
    shareNothingNearConflictPair but on the same spec
    line, with no section condition (the compiler22
    definition). -/
def shareNothingSameLineConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.line == b.line
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler40 chunked pair-list proofs, as for the
    thEmit list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_near_block}

{share_nothing_same_line_block}

private def synthShareNothingDuty : SClause :=
  ⟨0, (some 3), 10, .must, 0, false, false, false, 0,
   [], [], "", 0, 0, 0, [], [], [], [], 0, 0, 0, 0⟩

private def synthShareNothingProhib : SClause :=
  ⟨1, (some 3), 12, .mustNot, 0, false, false, false,
   0, [], [], "", 0, 0, 0, [], [], [], [], 0, 0, 0, 0⟩

/-- Non-vacuity and gate disjointness of the compiler40
    share-nothing predicates: a same-section pair at
    line distance 2 sharing nothing fires the near
    predicate and not the same-line predicate; the
    same pair on one line fires the same-line
    predicate and not the near predicate; distance 3,
    a different section, a shared surface / gatedLow /
    rare backtick token or thEmit code, a mention side
    or the same modality do not fire the near
    predicate. -/
theorem share_nothing_nonvacuous :
    shareNothingNearConflictPair synthShareNothingDuty
        synthShareNothingProhib = true ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty synthShareNothingProhib
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 13 }}
      = false ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingNearConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          surfaceTokenMask := 1 }} = false ∧
    shareNothingNearConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingNearConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          rareObjTokens := [0] }} = false ∧
    shareNothingNearConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with thEmit := [9] }}
      = false ∧
    shareNothingNearConflictPair
        {{ synthShareNothingDuty with mention := true }}
        synthShareNothingProhib = false ∧
    shareNothingNearConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide

/-- Compiler round 41 share-nothing distance 3..6
    slice: as shareNothingNearConflictPair but at line
    distance 3..6 in the same section, the next
    proximity tier after the compiler40 distance 1..2
    tier, splitting the compiler40 distance >= 3
    remainder with the distance >= 7 tier.
    Enumerated separately, not merged into the
    code-less channels; adjudicated in
    reports/compiler41-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDist36ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (a.line + 3 == b.line || a.line + 4 == b.line
        || a.line + 5 == b.line || a.line + 6 == b.line
        || b.line + 3 == a.line || b.line + 4 == a.line
        || b.line + 5 == a.line || b.line + 6 == a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler41 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_mid_block}

/-- Non-vacuity and gate disjointness of the compiler41
    share-nothing distance 3..6 predicate: a
    same-section pair at line distance 4 sharing
    nothing fires it and not the near or same-line
    predicates; distance 2, distance 7, the same line,
    a different section, a shared surface / gatedLow /
    rare backtick token or thEmit code, a mention side
    or the same modality do not fire it. -/
theorem share_nothing_dist36_nonvacuous :
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 14 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 14 }}
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 14 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        synthShareNothingProhib = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 17 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 14, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 14, surfaceTokenMask := 1 }} = false ∧
    shareNothingDist36ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 14, gatedLowSurfaceTokenMask := 1 }}
      = false ∧
    shareNothingDist36ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 14, rareObjTokens := [0] }} = false ∧
    shareNothingDist36ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 14, thEmit := [9] }} = false ∧
    shareNothingDist36ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with line := 14 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide

/-- Compiler round 42 share-nothing distance 7..20
    slice: as shareNothingNearConflictPair but at line
    distance 7..20 in the same section, the next
    proximity tier after the compiler41 distance 3..6
    tier, splitting the compiler41 distance >= 7
    remainder with the distance >= 21 tier.  The
    distance test uses truncated Nat subtraction in
    both directions (a difference below 7 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler42-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDist720ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((7 <= a.line - b.line && a.line - b.line <= 20)
        || (7 <= b.line - a.line
            && b.line - a.line <= 20))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler42 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_far720_block}

/-- Non-vacuity and gate disjointness of the compiler42
    share-nothing distance 7..20 predicate: a
    same-section pair at line distance 8 sharing
    nothing fires it and not the near, same-line or
    distance 3..6 predicates; distance 6, distance 21,
    the same line, a different section, a shared
    surface / gatedLow / rare backtick token or thEmit
    code, a mention side or the same modality do not
    fire it. -/
theorem share_nothing_dist720_nonvacuous :
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 18 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 18 }}
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 18 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 18 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 16 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 31 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 18, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 18, surfaceTokenMask := 1 }} = false ∧
    shareNothingDist720ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 18, gatedLowSurfaceTokenMask := 1 }}
      = false ∧
    shareNothingDist720ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 18, rareObjTokens := [0] }} = false ∧
    shareNothingDist720ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 18, thEmit := [9] }} = false ∧
    shareNothingDist720ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with line := 18 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide

/-- Compiler round 43 share-nothing distance 21..34
    slice: as shareNothingNearConflictPair but at line
    distance 21..34 in the same section, the next
    proximity tier after the compiler42 distance 7..20
    tier, splitting the compiler42 distance >= 21
    remainder with the distance >= 35 tier.  The
    distance test uses truncated Nat subtraction in
    both directions (a difference below 21 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler43-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDist2134ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((21 <= a.line - b.line && a.line - b.line <= 34)
        || (21 <= b.line - a.line
            && b.line - a.line <= 34))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler43 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_far2134_block}

/-- Non-vacuity and gate disjointness of the compiler43
    share-nothing distance 21..34 predicate: a
    same-section pair at line distance 25 sharing
    nothing fires it and not the near, same-line,
    distance 3..6 or distance 7..20 predicates;
    distance 20, distance 35, the same line, a
    different section, a shared surface / gatedLow /
    rare backtick token or thEmit code, a mention side
    or the same modality do not fire it. -/
theorem share_nothing_dist2134_nonvacuous :
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 30 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 45 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 35, surfaceTokenMask := 1 }} = false ∧
    shareNothingDist2134ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 35, gatedLowSurfaceTokenMask := 1 }}
      = false ∧
    shareNothingDist2134ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 35, rareObjTokens := [0] }} = false ∧
    shareNothingDist2134ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 35, thEmit := [9] }} = false ∧
    shareNothingDist2134ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide

/-- Compiler round 44 share-nothing distance 35..60
    slice: as shareNothingNearConflictPair but at line
    distance 35..60 in the same section, the next
    proximity tier after the compiler43 distance
    21..34 tier, splitting the compiler43 distance
    >= 35 remainder with the distance >= 61 tier.  The
    distance test uses truncated Nat subtraction in
    both directions (a difference below 35 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler44-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDist3560ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((35 <= a.line - b.line && a.line - b.line <= 60)
        || (35 <= b.line - a.line
            && b.line - a.line <= 60))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler44 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_far3560_block}

/-- Non-vacuity and gate disjointness of the compiler44
    share-nothing distance 35..60 predicate: a
    same-section pair at line distance 45 sharing
    nothing fires it and not the near, same-line,
    distance 3..6, distance 7..20 or distance 21..34
    predicates; distance 34, distance 61, the same
    line, a different section, a shared surface /
    gatedLow / rare backtick token or thEmit code, a
    mention side or the same modality do not fire
    it. -/
theorem share_nothing_dist3560_nonvacuous :
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 44 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 55, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 55, surfaceTokenMask := 1 }} = false ∧
    shareNothingDist3560ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 55, gatedLowSurfaceTokenMask := 1 }}
      = false ∧
    shareNothingDist3560ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 55, rareObjTokens := [0] }} = false ∧
    shareNothingDist3560ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 55, thEmit := [9] }} = false ∧
    shareNothingDist3560ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with line := 55 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide


/-- Compiler round 45 share-nothing distance >= 61
    slice: as shareNothingNearConflictPair but at line
    distance >= 61 in the same section, the final
    proximity tier after the compiler44 distance
    35..60 tier, exhausting the share-nothing
    same-section category.  The distance test uses
    truncated Nat subtraction in both directions (the
    direction that does not apply is 0, below 61).
    Enumerated separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler45-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDist61PlusConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (61 <= a.line - b.line || 61 <= b.line - a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler45 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_far61plus_block}

/-- Non-vacuity and gate disjointness of the compiler45
    share-nothing distance >= 61 predicate: a
    same-section pair at line distance 61 sharing
    nothing fires it and not the near, same-line,
    distance 3..6, distance 7..20, distance 21..34 or
    distance 35..60 predicates; distance 60, the same
    line, a different section, a shared surface /
    gatedLow / rare backtick token or thEmit code, a
    mention side or the same modality do not fire
    it. -/
theorem share_nothing_dist61plus_nonvacuous :
    shareNothingDist61PlusConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist61PlusConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 70 }}
      = false ∧
    shareNothingDist61PlusConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with line := 10 }}
      = false ∧
    shareNothingDist61PlusConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 71, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 71, surfaceTokenMask := 1 }} = false ∧
    shareNothingDist61PlusConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 71, gatedLowSurfaceTokenMask := 1 }}
      = false ∧
    shareNothingDist61PlusConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 71, rareObjTokens := [0] }} = false ∧
    shareNothingDist61PlusConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 71, thEmit := [9] }} = false ∧
    shareNothingDist61PlusConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with line := 71 }}
      = false ∧
    shareNothingDist61PlusConflictPair synthShareNothingDuty
        synthShareNothingDuty = false := by
  decide

/-- Compiler round 46 share-nothing different-section
    distance 1..20 slice: as
    shareNothingNearConflictPair but in different
    sections at line distance 1..20, the first
    different-section proximity tier after the
    same-section category was exhausted at compiler45.
    The distance test uses truncated Nat subtraction in
    both directions (a difference below 1 in the
    direction that does not apply is 0); distance 0
    stays in the same-line tier.  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler46-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiffNear20ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((1 <= a.line - b.line && a.line - b.line <= 20)
        || (1 <= b.line - a.line
            && b.line - a.line <= 20))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler46 chunked pair-list proof, as for the
    near list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_near20_block}

/-- Non-vacuity and gate disjointness of the compiler46
    share-nothing different-section distance 1..20
    predicate: a different-section pair at line
    distance 2 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60 or distance
    >= 61 predicates; the same section, distance 21,
    the same line, a shared surface / gatedLow / rare
    backtick token or thEmit code, a mention side or
    the same modality do not fire it. -/
theorem share_nothing_diff_near20_nonvacuous :
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty synthShareNothingProhib
      = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 31, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          secIdx := (some 4), surfaceTokenMask := 1 }}
      = false ∧
    shareNothingDiffNear20ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiffNear20ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          secIdx := (some 4), rareObjTokens := [0] }}
      = false ∧
    shareNothingDiffNear20ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          secIdx := (some 4), thEmit := [9] }} = false ∧
    shareNothingDiffNear20ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 47 share-nothing different-section
    distance 21..34 slice: as
    shareNothingDiffNear20ConflictPair but at line
    distance 21..34, the next different-section
    proximity tier after the compiler46 distance
    1..20 tier, splitting the compiler46 distance
    >= 21 remainder with the distance >= 35 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 21 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler47-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff2134ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((21 <= a.line - b.line && a.line - b.line <= 34)
        || (21 <= b.line - a.line
            && b.line - a.line <= 34))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler47 chunked pair-list proof, as for the
    diff-near20 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_2134_block}

/-- Non-vacuity and gate disjointness of the compiler47
    share-nothing different-section distance 21..34
    predicate: a different-section pair at line
    distance 25 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61 or different-section distance 1..20
    predicates; the same section, distance 20,
    distance 35, the same line, a shared surface /
    gatedLow / rare backtick token or thEmit code, a
    mention side or the same modality do not fire
    it. -/
theorem share_nothing_diff_2134_nonvacuous :
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 35 }}
      = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 30, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 45, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff2134ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff2134ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff2134ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff2134ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 35, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 48 share-nothing different-section
    distance 35..44 slice: as
    shareNothingDiff2134ConflictPair but at line
    distance 35..44, the next different-section
    proximity tier after the compiler47 distance
    21..34 tier, splitting the compiler47 distance
    >= 35 remainder with the distance >= 45 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 35 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler48-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff3544ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((35 <= a.line - b.line && a.line - b.line <= 44)
        || (35 <= b.line - a.line
            && b.line - a.line <= 44))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler48 chunked pair-list proof, as for the
    diff-2134 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_3544_block}

/-- Non-vacuity and gate disjointness of the compiler48
    share-nothing different-section distance 35..44
    predicate: a different-section pair at line
    distance 40 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20 or
    different-section distance 21..34 predicates; the
    same section, distance 34, distance 45, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_3544_nonvacuous :
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 50 }}
      = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 44, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 55, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff3544ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff3544ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff3544ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff3544ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 50, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 49 share-nothing different-section
    distance 45..54 slice: as
    shareNothingDiff3544ConflictPair but at line
    distance 45..54, the next different-section
    proximity tier after the compiler48 distance
    35..44 tier, splitting the compiler48 distance
    >= 45 remainder with the distance >= 55 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 45 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler49-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff4554ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((45 <= a.line - b.line && a.line - b.line <= 54)
        || (45 <= b.line - a.line
            && b.line - a.line <= 54))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler49 chunked pair-list proof, as for the
    diff-3544 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_4554_block}

/-- Non-vacuity and gate disjointness of the compiler49
    share-nothing different-section distance 45..54
    predicate: a different-section pair at line
    distance 50 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34 or
    different-section distance 35..44 predicates; the
    same section, distance 44, distance 55, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_4554_nonvacuous :
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 60 }}
      = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 54, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 65, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff4554ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff4554ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff4554ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff4554ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 60, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 50 share-nothing different-section
    distance 55..63 slice: as
    shareNothingDiff4554ConflictPair but at line
    distance 55..63, the next different-section
    proximity tier after the compiler49 distance
    45..54 tier, splitting the compiler49 distance
    >= 55 remainder with the distance >= 64 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 55 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler50-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff5563ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((55 <= a.line - b.line && a.line - b.line <= 63)
        || (55 <= b.line - a.line
            && b.line - a.line <= 63))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler50 chunked pair-list proof, as for the
    diff-3544 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_5563_block}

/-- Non-vacuity and gate disjointness of the compiler50
    share-nothing different-section distance 55..63
    predicate: a different-section pair at line
    distance 60 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34 or
    different-section distance 35..44 or
    different-section distance 45..54 predicates; the
    same section, distance 54, distance 64, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_5563_nonvacuous :
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 70 }}
      = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 64, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 74, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff5563ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff5563ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff5563ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff5563ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 70, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide


/-- Compiler round 51 share-nothing different-section
    distance 64..71 slice: as
    shareNothingDiff5563ConflictPair but at line
    distance 64..71, the next different-section
    proximity tier after the compiler50 distance
    55..63 tier, splitting the compiler50 distance
    >= 64 remainder with the distance >= 72 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 64 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler51-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff6471ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((64 <= a.line - b.line && a.line - b.line <= 71)
        || (64 <= b.line - a.line
            && b.line - a.line <= 71))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler51 chunked pair-list proof, as for the
    diff-5563 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_6471_block}

/-- Non-vacuity and gate disjointness of the compiler51
    share-nothing different-section distance 64..71
    predicate: a different-section pair at line
    distance 68 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54 or
    different-section distance 55..63 predicates; the
    same section, distance 63, distance 72, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_6471_nonvacuous :
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 78 }}
      = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 73, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 82, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff6471ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff6471ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff6471ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff6471ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 78, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide


/-- Compiler round 52 share-nothing different-section
    distance 72..79 slice: as
    shareNothingDiff6471ConflictPair but at line
    distance 72..79, the next different-section
    proximity tier after the compiler51 distance
    64..71 tier, splitting the compiler51 distance
    >= 72 remainder with the distance >= 80 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 72 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler52-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff7279ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((72 <= a.line - b.line && a.line - b.line <= 79)
        || (72 <= b.line - a.line
            && b.line - a.line <= 79))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler52 chunked pair-list proof, as for the
    diff-6471 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_7279_block}

/-- Non-vacuity and gate disjointness of the compiler52
    share-nothing different-section distance 72..79
    predicate: a different-section pair at line
    distance 75 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63 or
    different-section distance 64..71 predicates; the
    same section, distance 71, distance 80, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_7279_nonvacuous :
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 85 }}
      = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 81, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 90, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff7279ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff7279ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff7279ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff7279ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 85, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 53 share-nothing different-section
    distance 80..86 slice: as
    shareNothingDiff7279ConflictPair but at line
    distance 80..86, the next different-section
    proximity tier after the compiler52 distance
    72..79 tier, splitting the compiler52 distance
    >= 80 remainder with the distance >= 87 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 80 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler53-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff8086ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((80 <= a.line - b.line && a.line - b.line <= 86)
        || (80 <= b.line - a.line
            && b.line - a.line <= 86))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler52 chunked pair-list proof, as for the
    diff-7279 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_8086_block}

/-- Non-vacuity and gate disjointness of the compiler53
    share-nothing different-section distance 80..86
    predicate: a different-section pair at line
    distance 83 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63 or
    different-section distance 64..71 or
    different-section distance 72..79 predicates; the
    same section, distance 79, distance 87, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_8086_nonvacuous :
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 93 }}
      = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 89, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 97, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff8086ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff8086ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff8086ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff8086ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 93, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 54 share-nothing different-section
    distance 87..95 slice: as
    shareNothingDiff8086ConflictPair but at line
    distance 87..95, the next different-section
    proximity tier after the compiler53 distance
    80..86 tier, splitting the compiler53 distance
    >= 87 remainder with the distance >= 96 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 87 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler54-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff8795ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((87 <= a.line - b.line && a.line - b.line <= 95)
        || (87 <= b.line - a.line
            && b.line - a.line <= 95))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler54 chunked pair-list proof, as for the
    diff-8086 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_8795_block}

/-- Non-vacuity and gate disjointness of the compiler54
    share-nothing different-section distance 87..95
    predicate: a different-section pair at line
    distance 91 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79 or
    different-section distance 80..86 predicates; the
    same section, distance 86, distance 96, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_8795_nonvacuous :
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 101 }}
      = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 96, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 106, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff8795ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff8795ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff8795ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff8795ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 101, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 55 share-nothing different-section
    distance 96..104 slice: as
    shareNothingDiff8795ConflictPair but at line
    distance 96..104, the next different-section
    proximity tier after the compiler54 distance
    87..95 tier, splitting the compiler54 distance
    >= 96 remainder with the distance >= 105 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 96 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler55-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff96104ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((96 <= a.line - b.line && a.line - b.line <= 104)
        || (96 <= b.line - a.line
            && b.line - a.line <= 104))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler55 chunked pair-list proof, as for the
    diff-8795 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_96104_block}

/-- Non-vacuity and gate disjointness of the compiler55
    share-nothing different-section distance 96..104
    predicate: a different-section pair at line
    distance 100 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86 or
    different-section distance 87..95 predicates; the
    same section, distance 95, distance 105, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_96104_nonvacuous :
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 110 }}
      = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 105, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 115, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff96104ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff96104ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff96104ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff96104ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 110, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 56 share-nothing different-section
    distance 105..112 slice: as
    shareNothingDiff96104ConflictPair but at line
    distance 105..112, the next different-section
    proximity tier after the compiler55 distance
    96..104 tier, splitting the compiler55 distance
    >= 105 remainder with the distance >= 113 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 105 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler56-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff105112ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((105 <= a.line - b.line && a.line - b.line <= 112)
        || (105 <= b.line - a.line
            && b.line - a.line <= 112))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler56 chunked pair-list proof, as for the
    diff-96104 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_105112_block}

/-- Non-vacuity and gate disjointness of the compiler56
    share-nothing different-section distance 105..112
    predicate: a different-section pair at line
    distance 108 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95 or
    different-section distance 96..104 predicates; the
    same section, distance 104, distance 113, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_105112_nonvacuous :
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 118 }}
      = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 114, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 123, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff105112ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff105112ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff105112ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff105112ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 118, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 57 share-nothing different-section
    distance 113..121 slice: as
    shareNothingDiff105112ConflictPair but at line
    distance 113..121, the next different-section
    proximity tier after the compiler56 distance
    105..112 tier, splitting the compiler56 distance
    >= 113 remainder with the distance >= 122 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 113 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler57-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff113121ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((113 <= a.line - b.line && a.line - b.line <= 121)
        || (113 <= b.line - a.line
            && b.line - a.line <= 121))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler57 chunked pair-list proof, as for the
    diff-105112 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_113121_block}

/-- Non-vacuity and gate disjointness of the compiler57
    share-nothing different-section distance 113..121
    predicate: a different-section pair at line
    distance 117 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112 predicates; the
    same section, distance 112, distance 122, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_113121_nonvacuous :
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 127 }}
      = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 122, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 132, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff113121ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff113121ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff113121ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff113121ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 127, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 58 share-nothing different-section
    distance 122..130 slice: as
    shareNothingDiff122130ConflictPair but at line
    distance 122..130, the next different-section
    proximity tier after the compiler58 distance
    122..130 tier, splitting the compiler58 distance
    >= 122 remainder with the distance >= 131 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 122 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler58-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff122130ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((122 <= a.line - b.line && a.line - b.line <= 130)
        || (122 <= b.line - a.line
            && b.line - a.line <= 130))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler58 chunked pair-list proof, as for the
    diff-122130 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_122130_block}

/-- Non-vacuity and gate disjointness of the compiler58
    share-nothing different-section distance 122..130
    predicate: a different-section pair at line
    distance 126 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112 or
    different-section distance 122..130 predicates; the
    same section, distance 121, distance 131, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_122130_nonvacuous :
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 136 }}
      = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 131, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 141, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff122130ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff122130ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff122130ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff122130ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 136, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 59 share-nothing different-section
    distance 131..139 slice: as
    shareNothingDiff122130ConflictPair but at line
    distance 131..139, the next different-section
    proximity tier after the compiler58 distance
    122..130 tier, splitting the compiler58 distance
    >= 131 remainder with the distance >= 140 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 131 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler59-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff131139ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((131 <= a.line - b.line && a.line - b.line <= 139)
        || (131 <= b.line - a.line
            && b.line - a.line <= 139))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler59 chunked pair-list proof, as for the
    diff-131139 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_131139_block}

/-- Non-vacuity and gate disjointness of the compiler59
    share-nothing different-section distance 131..139
    predicate: a different-section pair at line
    distance 135 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121 or
    different-section distance 122..130 predicates; the
    same section, distance 130, distance 140, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_131139_nonvacuous :
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 145 }}
      = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 140, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 150, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff131139ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff131139ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff131139ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff131139ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 145, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 62 share-nothing different-section
    distance 140..151 slice: as
    shareNothingDiff140151ConflictPair but at line
    distance 140..151, the next different-section
    proximity tier after the compiler59 distance
    131..139 tier, splitting the compiler59 distance
    >= 140 remainder with the distance >= 152 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 140 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler62-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff140151ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((140 <= a.line - b.line && a.line - b.line <= 151)
        || (140 <= b.line - a.line
            && b.line - a.line <= 151))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler62 chunked pair-list proof, as for the
    diff-140151 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_140151_block}

/-- Non-vacuity and gate disjointness of the compiler62
    share-nothing different-section distance 140..151
    predicate: a different-section pair at line
    distance 145 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139 predicates; the
    same section, distance 139, distance 152, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_140151_nonvacuous :
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 155 }}
      = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 149, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 162, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff140151ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff140151ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff140151ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff140151ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 155, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 63 share-nothing different-section
    distance 152..161 slice: as
    shareNothingDiff152161ConflictPair but at line
    distance 152..161, the next different-section
    proximity tier after the compiler62 distance
    140..151 tier, splitting the compiler62 distance
    >= 152 remainder with the distance >= 162 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 152 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler63-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff152161ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((152 <= a.line - b.line && a.line - b.line <= 161)
        || (152 <= b.line - a.line
            && b.line - a.line <= 161))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler63 chunked pair-list proof, as for the
    diff-152161 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_152161_block}

/-- Non-vacuity and gate disjointness of the compiler63
    share-nothing different-section distance 152..161
    predicate: a different-section pair at line
    distance 156 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139 or
    different-section distance 140..151 predicates; the
    same section, distance 151, distance 162, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_152161_nonvacuous :
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 166 }}
      = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 161, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 172, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff152161ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff152161ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff152161ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff152161ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 166, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 64 share-nothing different-section
    distance 162..169 slice: as
    shareNothingDiff162169ConflictPair but at line
    distance 162..169, the next different-section
    proximity tier after the compiler64 distance
    152..161 tier, splitting the compiler64 distance
    >= 162 remainder with the distance >= 170 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 162 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler64-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff162169ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((162 <= a.line - b.line && a.line - b.line <= 169)
        || (162 <= b.line - a.line
            && b.line - a.line <= 169))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler64 chunked pair-list proof, as for the
    diff-162169 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_162169_block}

/-- Non-vacuity and gate disjointness of the compiler64
    share-nothing different-section distance 162..169
    predicate: a different-section pair at line
    distance 165 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151 or
    different-section distance 152..161 predicates; the
    same section, distance 161, distance 170, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_162169_nonvacuous :
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 175 }}
      = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 171, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 180, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff162169ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff162169ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff162169ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff162169ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 175, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 65 share-nothing different-section
    distance 170..176 slice: as
    shareNothingDiff170176ConflictPair but at line
    distance 170..176, the next different-section
    proximity tier after the compiler64 distance
    162..169 tier, splitting the compiler64 distance
    >= 170 remainder with the distance >= 177 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 170 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler65-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff170176ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((170 <= a.line - b.line && a.line - b.line <= 176)
        || (170 <= b.line - a.line
            && b.line - a.line <= 176))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler65 chunked pair-list proof, as for the
    diff-170176 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_170176_block}

/-- Non-vacuity and gate disjointness of the compiler65
    share-nothing different-section distance 170..176
    predicate: a different-section pair at line
    distance 173 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151,
    different-section distance 152..161 or
    different-section distance 162..169 predicates; the
    same section, distance 169, distance 177, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_170176_nonvacuous :
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 183 }}
      = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 179, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 187, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff170176ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff170176ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff170176ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff170176ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 183, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Compiler round 66 share-nothing different-section
    distance 177..183 slice: as
    shareNothingDiff177183ConflictPair but at line
    distance 177..183, the next different-section
    proximity tier after the compiler66 distance
    177..183 tier, splitting the compiler66 distance
    >= 177 remainder with the distance >= 184 tier.
    The distance test uses truncated Nat subtraction
    in both directions (a difference below 177 in the
    direction that does not apply is 0).  Enumerated
    separately, not merged into the code-less
    channels; adjudicated in
    reports/compiler66-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def shareNothingDiff177183ConflictPair (a b : SClause) :
    Bool :=
  !a.mention && !b.mention
    && !a.historical && !b.historical
    && a.modality == .must && b.modality == .mustNot
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((177 <= a.line - b.line && a.line - b.line <= 183)
        || (177 <= b.line - a.line
            && b.line - a.line <= 183))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler66 chunked pair-list proof, as for the
    diff-177183 list above (chunks split by live must
    clause, chunk target 25; chunking changes only
    the proof form). -/
{share_nothing_diff_177183_block}

/-- Non-vacuity and gate disjointness of the compiler66
    share-nothing different-section distance 177..183
    predicate: a different-section pair at line
    distance 180 sharing nothing fires it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151,
    different-section distance 152..161 or
    different-section distance 162..169 or
    different-section distance 177..183 predicates; the
    same section, distance 176, distance 184, the same
    line, a shared surface / gatedLow / rare backtick
    token or thEmit code, a mention side or the same
    modality do not fire it. -/
theorem share_nothing_diff_177183_nonvacuous :
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = true ∧
    shareNothingNearConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingSameLineConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDist36ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDist720ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDist2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDist3560ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDist61PlusConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiffNear20ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff2134ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff3544ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff4554ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff5563ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff6471ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff7279ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff8086ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff8795ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff96104ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff105112ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff113121ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff122130ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff131139ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff140151ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff152161ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff162169ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff170176ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with line := 190 }}
      = false ∧
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 186, secIdx := (some 4) }} = false ∧
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 194, secIdx := (some 4) }} = false ∧
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty
        {{ synthShareNothingProhib with
          line := 10, secIdx := (some 4) }} = false ∧
    shareNothingDiff177183ConflictPair
        {{ synthShareNothingDuty with
          surfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4),
          surfaceTokenMask := 1 }} = false ∧
    shareNothingDiff177183ConflictPair
        {{ synthShareNothingDuty with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false ∧
    shareNothingDiff177183ConflictPair
        {{ synthShareNothingDuty with
          rareObjTokens := [0] }}
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4),
          rareObjTokens := [0] }} = false ∧
    shareNothingDiff177183ConflictPair
        {{ synthShareNothingDuty with thEmit := [9] }}
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4), thEmit := [9] }}
      = false ∧
    shareNothingDiff177183ConflictPair
        {{ synthShareNothingDuty with mention := true }}
        {{ synthShareNothingProhib with
          line := 190, secIdx := (some 4) }} = false ∧
    shareNothingDiff177183ConflictPair
        synthShareNothingDuty synthShareNothingDuty
      = false := by
  decide

/-- Round 11 overflow signal: at least two shared overflow
    tokens (clearing the lowest set bit leaves a bit). -/
def overflowHasTwoBits (n : Nat) : Bool :=
  n != 0 && (n &&& (n - 1)) != 0

/-- Round 11 adjudicatable signal subset of the surface
    overflow, extended in round 12 and compiler round 21:
    (band) a shared token of df 6..8, (multi) at least two
    shared overflow tokens, (line) same spec line,
    (section) same spec section, (adjband) a shared token
    of df 9..38, or (adjword) a shared glyph/case word
    token -- the last two are exactly the compiler12-20
    adjudicated slices, marked by
    `surfaceAdjudicatedOverflowMask`.  Selecting the
    subset is not a verdict on the residual (single shared
    token of df >= 39, neither adjudicated word, different
    lines and different sections), which stays
    UNADJUDICATED; the residual is empty on the current
    spec only because the adjudicated slices partition
    it. -/
def surfaceOverflowSignal (shared : Nat) (sameLine : Bool)
    (sameSection : Bool) : Bool :=
  (shared &&& surfaceBandMask) != 0
    || (shared &&& surfaceAdjudicatedOverflowMask) != 0
    || overflowHasTwoBits shared || sameLine || sameSection

/-- Round 11 main overflow-subset candidate predicate: a
    code-less must/mustNot pair, at least one token-less
    side, sharing only df > 5 surface tokens (no df 2..5
    surface token, no specific/generic backtick token),
    with an overflow signal (band/multi/line/section/
    adjband/adjword).  Disjoint
    from `surfaceConflictPair` by construction.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of contradiction;
    the non-signal overflow residual remains
    UNADJUDICATED. -/
def surfaceOverflowSubsetConflictPair (a b : SClause) : Bool :=
  codelessEligible a && codelessEligible b
    && a.modality == .must && b.modality == .mustNot
    && (a.objTokenCount == 0 || b.objTokenCount == 0)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) != 0
    && surfaceOverflowSignal
        (a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        (a.line == b.line)
        (a.secIdx.isSome && a.secIdx == b.secIdx)
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)

/-- Compiler21 chunked pair-list proof: a single `decide`
    on the whole subset list stack-overflows Lean 4.22.0
    at the default stack once the list reaches ~2301
    pairs (measured; 1148 still decides), so the list is
    proved in chunks of at most ~400 pairs split by must
    clause and concatenated in the _eq theorem.  Chunking
    changes only the proof form, not the pair set. -/
{overflow_subset_block}

/-- Non-vacuity and gate disjointness of the compiler27
    gated band-surface predicate: a coded-side
    token-less pair sharing a df 6..8 band token (and
    no df 2..5 token) fires it and not the surface,
    gated-surface, gated coded-surface or overflow
    subset predicates; the same sharing pair with both
    sides code-less and token-less is in the overflow
    subset (band signal) and does not fire it; both
    sides code-less but backticked fires it again;
    sharing a df 2..5 token, a thEmit code or a rare
    backtick token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band_surface_nonvacuous :
    gatedBandSurfaceConflictPair
        synthGatedBandSurfaceDuty
        synthGatedBandSurfaceProhib = true ∧
    surfaceConflictPair synthGatedBandSurfaceDuty
        synthGatedBandSurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBandSurfaceDuty
        synthGatedBandSurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBandSurfaceDuty
        synthGatedBandSurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBandSurfaceDuty
        synthGatedBandSurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBandSurfaceDuty with
          thMention := [] }}
        synthGatedBandSurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBandSurfaceDuty with
          thMention := [] }}
        synthGatedBandSurfaceProhib = true ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBandSurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBandSurfaceProhib with
          objTokenCount := 1 }} = true ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBandSurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBandSurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBandSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBandSurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBandSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBandSurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBandSurfaceDuty
        synthGatedBandSurfaceDuty = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler28
    gated band2-surface predicate: a coded-side
    token-less pair sharing a df 9..11 band token (and
    no df 2..8 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface or overflow subset predicates; the
    same sharing pair with both sides code-less and
    token-less is in the overflow subset (adjband
    signal) and does not fire it; both sides code-less
    but backticked fires it again; sharing a df 2..5
    token, a df 6..8 token, a thEmit code or a rare
    backtick token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band2_surface_nonvacuous :
    gatedBand2SurfaceConflictPair
        synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = true ∧
    surfaceConflictPair synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          thMention := [] }}
        synthGatedBand2SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand2SurfaceDuty with
          thMention := [] }}
        synthGatedBand2SurfaceProhib = true ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBand2SurfaceProhib with
          objTokenCount := 1 }} = true ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand2SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
        {{ synthGatedBand2SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
        {{ synthGatedBand2SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
      = true ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand2SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand2SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand2SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand2SurfaceDuty
        synthGatedBand2SurfaceDuty = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler29
    gated band3-surface predicate: a coded-side
    token-less pair sharing a df 12..16 band token (and
    no df 2..11 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface or overflow
    subset predicates; the same sharing pair with both
    sides code-less and token-less is in the overflow
    subset (adjband signal) and does not fire it; both
    sides code-less but backticked fires it again;
    sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token, a thEmit code or a rare backtick
    token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band3_surface_nonvacuous :
    gatedBand3SurfaceConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = true ∧
    surfaceConflictPair synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          thMention := [] }}
        synthGatedBand3SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand3SurfaceDuty with
          thMention := [] }}
        synthGatedBand3SurfaceProhib = true ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBand3SurfaceProhib with
          objTokenCount := 1 }} = true ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand3SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
        {{ synthGatedBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
        {{ synthGatedBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
      = true ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
        {{ synthGatedBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
        {{ synthGatedBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
      = true ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand3SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand3SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand3SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand3SurfaceDuty
        synthGatedBand3SurfaceDuty = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler30
    gated band4-surface predicate: a coded-side
    token-less pair sharing a df 17..18 band token (and
    no df 2..16 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface or overflow subset predicates; the
    same sharing pair with both sides code-less and
    token-less is in the overflow subset (adjband
    signal) and does not fire it; both sides code-less
    but backticked fires it again; sharing a df 2..5
    token, a df 6..8 token, a df 9..11 token, a
    df 12..16 token, a thEmit code or a rare backtick
    token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band4_surface_nonvacuous :
    gatedBand4SurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = true ∧
    surfaceConflictPair synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceProhib = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          thMention := [] }}
        synthGatedBand4SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand4SurfaceDuty with
          thMention := [] }}
        synthGatedBand4SurfaceProhib = true ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBand4SurfaceProhib with
          objTokenCount := 1 }} = true ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
      = true ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
      = true ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
        {{ synthGatedBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
      = true ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand4SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand4SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand4SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand4SurfaceDuty
        synthGatedBand4SurfaceDuty = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler31
    gated band5-surface predicate: a coded-side
    token-less pair sharing a df 19..38 band token (and
    no df 2..18 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface or overflow
    subset predicates; the same sharing pair with both
    sides code-less and token-less is in the overflow
    subset (adjband signal) and does not fire it; both
    sides code-less but backticked fires it again;
    sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token, a df 12..16 token, a df 17..18
    token, a thEmit code or a rare backtick token moves
    the pair out of the slice; same-modality pairs do
    not fire. -/
theorem gated_band5_surface_nonvacuous :
    gatedBand5SurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = true ∧
    surfaceConflictPair synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceProhib = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          thMention := [] }}
        synthGatedBand5SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand5SurfaceDuty with
          thMention := [] }}
        synthGatedBand5SurfaceProhib = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBand5SurfaceProhib with
          objTokenCount := 1 }} = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
      = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
      = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
      = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
      = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
        {{ synthGatedBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
      = true ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand5SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand5SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand5SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand5SurfaceDuty
        synthGatedBand5SurfaceDuty = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler32
    gated band6-surface predicate: a both-backticked
    pair sharing a df 39..54 band token (and no
    df 2..38 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface or overflow subset predicates; a
    coded token-less-side sharing pair does not fire
    it (the token-less-side remainder of the band is
    the compiler33 slice), and the same sharing pair
    with both sides code-less and token-less is in
    the overflow subset (adjword signal) and does
    not fire it; both sides code-less but backticked
    fires it again (the gate is the backtick
    presence, not a coded side); sharing a df 2..5
    token, a df 6..8 token, a df 9..11 token, a
    df 12..16 token, a df 17..18 token, a df 19..38
    token, a thEmit code or a rare backtick token
    moves the pair out of the slice; same-modality
    pairs do not fire. -/
theorem gated_band6_surface_nonvacuous :
    gatedBand6SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = true ∧
    surfaceConflictPair synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedSurfaceConflictPair synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand6SurfaceProhib = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        {{ synthGatedBand6SurfaceProhib with
          objTokenCount := 0 }} = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand6SurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        {{ synthGatedBand6SurfaceProhib with
          objTokenCount := 0 }} = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          thMention := [] }}
        synthGatedBand6SurfaceProhib = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand6SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand6SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand6SurfaceDuty
        synthGatedBand6SurfaceDuty = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler33
    gated band6 token-less-surface predicate: a coded
    token-less-side pair sharing a df 39..54 band
    token (and no df 2..38 token) fires it and not
    the surface, gated-surface, gated coded-surface,
    gated band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface, gated band6-surface (both-backticked
    sub-tier) or overflow subset predicates; the same
    sharing pair with both sides code-less and
    token-less is in the overflow subset (adjword
    signal) and does not fire it (the coded-side
    gate); both sides backticked does not fire it
    and fires the compiler32 predicate instead (the
    token-less-side gate, completing the band tier);
    a coded token-less mustNot side fires it again;
    sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token, a df 12..16 token, a df 17..18
    token, a df 19..38 token, a thEmit code or a
    rare backtick token moves the pair out of the
    slice; same-modality pairs do not fire. -/
theorem gated_band6_tokenless_surface_nonvacuous :
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = true ∧
    surfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedSurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          objTokenCount := 0 }} = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          objTokenCount := 0 }} = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          objTokenCount := 1 }}
        synthGatedBand6TokenlessSurfaceProhib = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          objTokenCount := 1 }}
        synthGatedBand6TokenlessSurfaceProhib = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          thMention := [], objTokenCount := 1 }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          thMention := [7], objTokenCount := 0 }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = true ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand6TokenlessSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand6TokenlessSurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand6TokenlessSurfaceDuty
        synthGatedBand6TokenlessSurfaceDuty = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler34
    gated band7-surface predicate: a both-backticked
    pair sharing a df > 54 band token (and no
    df 2..54 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface, gated band6-surface, gated band6
    token-less-surface or overflow subset predicates;
    making one side token-less moves it out of this
    slice, and with both sides code-less and
    token-less it is in the overflow subset (adjword
    signal); both sides code-less but backticked
    fires it again (the gate is the backtick
    presence, not a coded side); sharing a df 2..5
    token, a df 6..8 token, a df 9..11 token, a
    df 12..16 token, a df 17..18 token, a df 19..38
    token, a df 39..54 token, a thEmit code or a rare
    backtick token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band7_surface_nonvacuous :
    gatedBand7SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = true ∧
    surfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedSurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand7SurfaceProhib = false ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        {{ synthGatedBand7SurfaceProhib with
          objTokenCount := 0 }} = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand7SurfaceDuty with
          thMention := [], objTokenCount := 0 }}
        {{ synthGatedBand7SurfaceProhib with
          objTokenCount := 0 }} = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          thMention := [] }}
        synthGatedBand7SurfaceProhib = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand6SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand7SurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7SurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand7SurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7SurfaceDuty
        synthGatedBand7SurfaceDuty = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler35
    gated band7 must-token-less surface predicate: a
    coded must-side token-less pair sharing a df > 54
    band token (and no df 2..54 token) fires it and
    not the surface, gated-surface, gated
    coded-surface, gated band-surface, gated
    band2-surface, gated band3-surface, gated
    band4-surface, gated band5-surface, gated
    band6-surface, gated band6 token-less-surface,
    gated band7-surface (both-backticked) or overflow
    subset predicates; making the must side
    backticked moves it out of this slice and into
    the compiler34 predicate; a coded token-less
    mustNot side fires it again; both sides code-less
    with a token-less side is in the overflow subset
    (adjword signal) and does not fire it (the
    coded-side gate); sharing a df 2..5 token, a
    df 6..8 token, a df 9..11 token, a df 12..16
    token, a df 17..18 token, a df 19..38 token, a
    df 39..54 token, a thEmit code or a rare backtick
    token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band7_must_tokenless_surface_nonvacuous :
    gatedBand7MustTokenlessSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = true ∧
    surfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          objTokenCount := 1 }}
        synthGatedBand7MustTokenlessSurfaceProhib
      = false ∧
    gatedBand7SurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          objTokenCount := 1 }}
        synthGatedBand7MustTokenlessSurfaceProhib
      = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with thMention := [7],
            objTokenCount := 0 }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with objTokenCount := 0 }} = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with objTokenCount := 0 }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceTokenMask := 1 }} = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }} = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with thEmit := [9] }} = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustTokenlessSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand7MustTokenlessSurfaceProhib
          with rareObjTokens := [0] }} = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        synthGatedBand7MustTokenlessSurfaceDuty
        synthGatedBand7MustTokenlessSurfaceDuty
      = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler36
    gated band7 coded-must-only surface predicate: a
    coded backticked must / code-less token-less
    mustNot pair sharing a df > 54
    band token (and no df 2..54 token) fires it and
    not the surface, gated-surface, gated
    coded-surface, gated band-surface, gated
    band2-surface, gated band3-surface, gated
    band4-surface, gated band5-surface, gated
    band6-surface, gated band6 token-less-surface,
    gated band7-surface (both-backticked), gated
    band7 must-token-less surface (compiler35) or
    overflow subset predicates; making the must side
    token-less moves it out of this slice and into
    the compiler35 predicate; making the mustNot
    side backticked moves it into the compiler34
    predicate; a coded mustNot side is the
    mustNot-coded remainder and does not fire it;
    both sides code-less with a token-less side is
    in the overflow subset (adjword signal) and does
    not fire it (the coded-must gate); sharing a df 2..5 token, a
    df 6..8 token, a df 9..11 token, a df 12..16
    token, a df 17..18 token, a df 19..38 token, a
    df 39..54 token, a thEmit code or a rare backtick
    token moves the pair out of the slice;
    same-modality pairs do not fire. -/
theorem gated_band7_must_coded_only_surface_nonvacuous :
    gatedBand7MustCodedOnlySurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = true ∧
    surfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedSurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand7MustCodedOnlySurfaceProhib
      = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand7MustCodedOnlySurfaceProhib
      = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with objTokenCount := 1 }} = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with objTokenCount := 1 }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with thMention := [7] }} = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with thMention := [7],
            objTokenCount := 0 }} = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with objTokenCount := 0 }} = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          thMention := [] }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with objTokenCount := 0 }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceTokenMask := 1 }} = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }} = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }} = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }} = true ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with thEmit := [9] }} = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustCodedOnlySurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand7MustCodedOnlySurfaceProhib
          with rareObjTokens := [0] }} = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        synthGatedBand7MustCodedOnlySurfaceDuty
        synthGatedBand7MustCodedOnlySurfaceDuty
      = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler37
    gated band7 mustNot-coded surface predicate: a
    code-less backticked must / coded token-less
    mustNot pair sharing a df > 54 band token (and
    no df 2..54 token) fires it and not the surface,
    gated-surface, gated coded-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface, gated band6-surface, gated band6
    token-less-surface, gated band7-surface
    (both-backticked), gated band7 must-token-less
    surface (compiler35), gated band7
    coded-must-only surface (compiler36) or overflow
    subset predicates; making the must side
    token-less moves it out of this slice and into
    the compiler35 predicate; making the mustNot
    side backticked moves it into the compiler34
    predicate; a code-less mustNot side does not
    fire it (both sides code-less with a token-less
    side is in the overflow subset, adjword signal,
    and a coded must with a code-less mustNot is
    the compiler36 predicate); a both-coded pair
    still fires it (the must side may be coded);
    sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token, a df 12..16 token, a df 17..18
    token, a df 19..38 token, a df 39..54 token, a
    thEmit code or a rare backtick token moves the
    pair out of the slice; same-modality pairs do
    not fire. -/
theorem gated_band7_mustnot_coded_surface_nonvacuous :
    gatedBand7MustNotCodedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = true ∧
    surfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedCodedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBandSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand2SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand3SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand4SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand5SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand6SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand7MustNotCodedSurfaceProhib
      = false ∧
    gatedBand7MustTokenlessSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          objTokenCount := 0 }}
        synthGatedBand7MustNotCodedSurfaceProhib
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          objTokenCount := 1 }}
      = false ∧
    gatedBand7SurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          objTokenCount := 1 }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        {{ synthGatedBand7MustNotCodedSurfaceProhib with thMention := [] }}
      = false ∧
    surfaceOverflowSubsetConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        {{ synthGatedBand7MustNotCodedSurfaceProhib with thMention := [] }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with thMention := [7] }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with thMention := [] }}
      = false ∧
    gatedBand7MustCodedOnlySurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with thMention := [7] }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with thMention := [] }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with thMention := [7] }}
        synthGatedBand7MustNotCodedSurfaceProhib
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceTokenMask := 1 }}
      = false ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = false ∧
    gatedBandSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand2SurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand3SurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand4SurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand5SurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = false ∧
    gatedBand6TokenlessSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          thEmit := [9] }}
      = false ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        {{ synthGatedBand7MustNotCodedSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedBand7MustNotCodedSurfaceProhib with
          rareObjTokens := [0] }}
      = false ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        synthGatedBand7MustNotCodedSurfaceDuty
        synthGatedBand7MustNotCodedSurfaceDuty
      = false := by
  decide

private def synthGenericDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [0], [], 0, 0, 1, 0⟩

private def synthGenericProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [0], [], 0, 0, 1, 0⟩

private def synthSurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 1, 0, 0, 0⟩

private def synthSurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 1, 0, 1, 0⟩

private def synthGatedSurfaceDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 1, 0, 1, 0⟩

/-- Non-vacuity of the round-7 predicates, and disjointness
    witnesses: the generic pair is not a specific or surface
    candidate, the surface pair (one token-less side) is not
    a specific or generic candidate, and same-modality pairs
    do not fire. -/
theorem generic_surface_nonvacuous :
    genericConflictPair synthGenericDuty
        synthGenericProhib = true ∧
    codelessConflictPair synthGenericDuty
        synthGenericProhib = false ∧
    surfaceConflictPair synthGenericDuty
        synthGenericProhib = false ∧
    surfaceConflictPair synthSurfaceDuty
        synthSurfaceProhib = true ∧
    codelessConflictPair synthSurfaceDuty
        synthSurfaceProhib = false ∧
    genericConflictPair synthSurfaceDuty
        synthSurfaceProhib = false ∧
    genericConflictPair synthGenericDuty
        synthGenericDuty = false ∧
    surfaceConflictPair synthSurfaceDuty
        synthSurfaceDuty = false := by
  decide

/-- Round 9 ambiguous-form kind names, priority order:
    0 = ambProhib (できない/できず/許容されない/許されない/
    認められない/認めず), 1 = ambPermit (できる/でき、/
    許容する・され・し/許され/認める/認められる),
    2 = ambDuty (ものとする/必要である・だ・とする・とし/
    義務である・とする), 3 = ambShould (推奨される・する・
    され/望ましい).  Lexicon in the generator docstring. -/
def ambKindNames : List String := {amb_kind_names_lean}

/-- One marker-less segment carrying an ambiguous deontic
    form (round 9).  Fields mirror `SClause` minus modality
    and marker kind; `ambKind` indexes `ambKindNames`.
    These rows are NOT main clauses and are not merged into
    the modality counts: the forms are ambiguous between
    inability/ability/definition/note and a deontic
    reading.  Token ids/mask use the same code-less
    dictionaries as `SClause` (df universe is the main
    code-less clauses; round 10 rareTokenNames covers every
    remaining backtick token, so every backtick object
    token carries exactly one dictionary id). -/
structure AClause where
  idx : Nat
  secIdx : Option Nat
  line : Nat
  ambKind : Nat
  historical : Bool
  hasCond : Bool
  actor : Nat
  thEmit : List Nat
  thMention : List Nat
  excerpt : String
  subjectMask : Nat
  primarySubject : Nat
  condMask : Nat
  condNums : List Nat
  specificObjTokens : List Nat
  genericObjTokens : List Nat
  rareObjTokens : List Nat
  surfaceTokenMask : Nat
  surfaceOverflowTokenMask : Nat
  objTokenCount : Nat
  gatedLowSurfaceTokenMask : Nat
  deriving DecidableEq, Repr

def ambClausesS : List AClause := [
{amb_rows_lean}
]

theorem ambClausesS_length :
    ambClausesS.length = {len(amb)} := by
  decide

set_option maxRecDepth 8192 in
theorem ambClausesS_kind_counts :
    (ambClausesS.filter (fun a => a.ambKind == 0)).length
      = {amb_counts['ambProhib']} ∧
    (ambClausesS.filter (fun a => a.ambKind == 1)).length
      = {amb_counts['ambPermit']} ∧
    (ambClausesS.filter (fun a => a.ambKind == 2)).length
      = {amb_counts['ambDuty']} ∧
    (ambClausesS.filter (fun a => a.ambKind == 3)).length
      = {amb_counts['ambShould']} := by
  decide

/-- Compiler round 39 marked-segment ambiguous-form
    inventory: one row per segment carrying both an
    ambiguous deontic form and a main marker (counted
    but not inventoried since round 9).  `ambKind`
    indexes `ambKindNames` (priority kind, as for
    `AClause`); `ambFormCount` counts every
    ambiguous-form occurrence in the segment (one
    current segment carries both a できる and a
    できない form); `clauseIdxs` are the `clausesS`
    rows extract emitted for the same segment, against
    which the form is adjudicated in
    reports/compiler39-k08.md.  The co-occurring main
    clause(s) already enter the pair universes; the
    ambiguous form is not separately paired against
    opposite-modality clauses elsewhere, and these rows
    are NOT merged into the modality or `ambClausesS`
    counts. -/
structure MarkedAmbSegment where
  idx : Nat
  secIdx : Option Nat
  line : Nat
  ambKind : Nat
  ambFormCount : Nat
  historical : Bool
  clauseIdxs : List Nat
  excerpt : String
  deriving DecidableEq, Repr

def markedAmbSegments : List MarkedAmbSegment := [
{marked_rows_lean}
]

theorem markedAmbSegments_counts :
    markedAmbSegments.length = {len(marked_amb)} ∧
    (markedAmbSegments.filter
      (fun a => a.ambKind == 0)).length
      = {marked_counts['ambProhib']} ∧
    (markedAmbSegments.filter
      (fun a => a.ambKind == 1)).length
      = {marked_counts['ambPermit']} ∧
    (markedAmbSegments.filter
      (fun a => a.ambKind == 2)).length
      = {marked_counts['ambDuty']} ∧
    (markedAmbSegments.filter
      (fun a => a.ambKind == 3)).length
      = {marked_counts['ambShould']} ∧
    markedAmbSegments.all
      (fun a => !a.clauseIdxs.isEmpty) = true := by
  decide

/-- Opposite main modality for an ambiguous kind:
    ambProhib (0) is checked against must clauses;
    ambPermit/ambDuty/ambShould against mustNot clauses. -/
def ambOpposite (k : Nat) (m : SMod) : Bool :=
  if k == 0 then m == .must else m == .mustNot

/-- Round 9 strong-channel ambiguous candidate predicate:
    an ambiguous segment and an opposite-modality main
    clause (mentions/historical excluded) sharing a
    specific backtick token or a thEmit diagnostic code.
    Round 10 enumerates the weak-generic, rare and
    weak-surface channels below; pairs sharing nothing,
    surface-overflow pairs and plain marker-less duties
    remain outside candidate generation.
    A candidate is not a contradiction, and absence of
    candidates would not prove absence of contradiction. -/
def ambConflictPair (a : AClause) (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && (a.specificObjTokens.any
          (fun t => t ∈ b.specificObjTokens)
        || a.thEmit.any (fun th => th ∈ b.thEmit))

/-- Main clauses pre-filtered by modality, so the pair
    computation below checks token/code sharing only
    against the opposite modality (filtering the whole
    table per ambiguous segment risks heartbeat limits,
    as in round 4/7). -/
def ambMainMusts : List SClause :=
  clausesS.filter (fun b => b.modality == .must)

def ambMainMustNots : List SClause :=
  clausesS.filter (fun b => b.modality == .mustNot)

def ambCandidatePairs : List (Nat × Nat) :=
  ambClausesS.flatMap (fun a =>
    ((if a.ambKind == 0 then ambMainMusts
      else ambMainMustNots).filter (fun b =>
      ambConflictPair a b)).map (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem ambCandidatePairs_eq :
    ambCandidatePairs = {amb_pairs_lean} := by
  decide

private def synthAmbProhib : AClause :=
  ⟨0, none, 0, 0, false, false, 0, [999], [], "",
   0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

private def synthAmbPermit : AClause :=
  ⟨1, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [0], [], [], 0, 0, 1, 0⟩

/-- Non-vacuity of the round-9 predicate: an ambProhib
    segment fires against a must clause sharing a specific
    token and a thEmit code, an ambPermit segment fires
    against a mustNot clause, and neither fires against
    the same-polarity modality. -/
theorem ambConflictPair_nonvacuous :
    ambConflictPair synthAmbProhib synthDuty = true ∧
    ambConflictPair synthAmbProhib synthProhib = false ∧
    ambConflictPair synthAmbPermit synthProhib = true ∧
    ambConflictPair synthAmbPermit synthDuty = false := by
  decide

/-- Round 10 weak-generic ambiguous candidate predicate:
    opposite modality, sharing a generic backtick token
    and no specific token or thEmit code (disjoint from
    `ambConflictPair` by construction).  A candidate is
    not a contradiction. -/
def ambWeakGenericConflictPair (a : AClause) (b : SClause) :
    Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

def ambWeakGenericCandidatePairs : List (Nat × Nat) :=
  ambClausesS.flatMap (fun a =>
    ((if a.ambKind == 0 then ambMainMusts
      else ambMainMustNots).filter (fun b =>
      ambWeakGenericConflictPair a b)).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem ambWeakGenericCandidatePairs_eq :
    ambWeakGenericCandidatePairs = {amb_wg_lean} := by
  decide

/-- Round 10 rare-token ambiguous candidate predicate:
    opposite modality, sharing a rare backtick token
    (code-less df 0..1) and no specific/generic token or
    thEmit code.  With the strong and weak-generic
    channels this makes the backtick-sharing union
    df-independent: specific/generic/rare partition every
    backtick object token.  A candidate is not a
    contradiction. -/
def ambRareConflictPair (a : AClause) (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

def ambRareCandidatePairs : List (Nat × Nat) :=
  ambClausesS.flatMap (fun a =>
    ((if a.ambKind == 0 then ambMainMusts
      else ambMainMustNots).filter (fun b =>
      ambRareConflictPair a b)).map (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem ambRareCandidatePairs_eq :
    ambRareCandidatePairs = {amb_rare_lean} := by
  decide

/-- Round 10 weak-surface ambiguous candidate predicate:
    opposite modality, at least one token-less side,
    sharing a df 2..5 surface token and no
    specific/generic/rare backtick token or thEmit code.
    Pairs sharing only a df > 5 surface token (surface
    overflow) remain outside candidate generation, counted
    in the header.  A candidate is not a contradiction,
    and absence of candidates would not prove absence of
    contradiction. -/
def ambWeakSurfaceConflictPair (a : AClause) (b : SClause) :
    Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && (a.objTokenCount == 0 || b.objTokenCount == 0)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

def ambWeakSurfaceCandidatePairs : List (Nat × Nat) :=
  ambClausesS.flatMap (fun a =>
    ((if a.ambKind == 0 then ambMainMusts
      else ambMainMustNots).filter (fun b =>
      ambWeakSurfaceConflictPair a b)).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem ambWeakSurfaceCandidatePairs_eq :
    ambWeakSurfaceCandidatePairs = {amb_ws_lean} := by
  decide

/-- Compiler round 23 gated-surface slice, ambiguous
    side: the pairs `ambWeakSurfaceConflictPair` drops
    only on its token-less gate.  Opposite modality, BOTH
    sides carrying a backtick object token, sharing a
    df 2..5 surface token and no specific/generic/rare
    backtick token or thEmit code.  Enumerated
    separately, not merged into the weak-surface channel;
    adjudicated in reports/compiler23-k08.md.  The rest
    of the gated shared-surface category stays
    UNADJUDICATED, counted in the header.  A candidate is
    not a contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedSurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

def ambGatedSurfaceCandidatePairs : List (Nat × Nat) :=
  ambClausesS.flatMap (fun a =>
    ((if a.ambKind == 0 then ambMainMusts
      else ambMainMustNots).filter (fun b =>
      ambGatedSurfaceConflictPair a b)).map
      (fun b => (a.idx, b.idx)))

set_option maxRecDepth 8192 in
theorem ambGatedSurfaceCandidatePairs_eq :
    ambGatedSurfaceCandidatePairs = {amb_gated_pairs_lean} := by
  decide

/-- Compiler round 27 gated band-surface slice,
    ambiguous side: the df 6..8 band tier of the
    gated shared-surface residual left by compiler
    round 26.  Opposite modality, BOTH sides carrying
    a backtick object token, sharing a df 6..8
    surface token (the band tier inside the overflow
    mask, marked by `surfaceBandMask`) and no df 2..5
    surface token, specific/generic/rare backtick
    token or thEmit code.  The token-less remainder
    is the ambiguous overflow channel whatever the
    clause side's coding (that channel has no
    coded-side gate), so unlike the main side there
    is no coded-side alternative here.  Enumerated
    separately, not merged into the ambiguous
    overflow channel; adjudicated in
    reports/compiler27-k08.md.  The rest of the gated
    shared-surface category stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedBandSurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler27 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band_block}

private def synthAmbGatedBandSurface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBandMask, 1, 0⟩

private def synthBandSurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBandMask, 1, 0⟩

/-- Compiler round 28 gated band2-surface slice,
    ambiguous side: the df 9..11 band tier of the
    gated shared-surface residual left by compiler
    round 27.  Opposite modality, BOTH sides carrying
    a backtick object token, sharing a df 9..11
    surface token (the next band tier inside the
    overflow mask, marked by `surfaceBand2Mask`) and
    no df 2..8 surface token, specific/generic/rare
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler28-k08.md.  The rest of the gated
    shared-surface category stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedBand2SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any
        (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler28 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band2_block}

private def synthAmbGatedBand2Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand2Mask, 1, 0⟩

private def synthBand2SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand2Mask, 1, 0⟩

/-- Compiler round 29 gated band3-surface slice,
    ambiguous side: the df 12..16 band tier of the
    gated shared-surface residual left by compiler
    round 28.  Opposite modality, BOTH sides carrying
    a backtick object token, sharing a df 12..16
    surface token (the next band tier inside the
    overflow mask, marked by `surfaceBand3Mask`) and
    no df 2..11 surface token, specific/generic/rare
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler29-k08.md.  The rest of the gated
    shared-surface category stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedBand3SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler29 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band3_block}

private def synthAmbGatedBand3Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand3Mask, 1, 0⟩

private def synthBand3SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand3Mask, 1, 0⟩

/-- Compiler round 30 gated band4-surface slice,
    ambiguous side: the df 17..18 band tier of the
    gated shared-surface residual left by compiler
    round 29.  Opposite modality, BOTH sides carrying
    a backtick object token, sharing a df 17..18
    surface token (the next band tier inside the
    overflow mask, marked by `surfaceBand4Mask`) and
    no df 2..16 surface token, specific/generic/rare
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler30-k08.md.  The rest of the gated
    shared-surface category stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedBand4SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler30 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band4_block}

private def synthAmbGatedBand4Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand4Mask, 1, 0⟩

private def synthBand4SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand4Mask, 1, 0⟩

/-- Compiler round 31 gated band5-surface slice,
    ambiguous side: the df 19..38 band tier of the
    gated shared-surface residual left by compiler
    round 30.  Opposite modality, BOTH sides carrying
    a backtick object token, sharing a df 19..38
    surface token (the next band tier inside the
    overflow mask, marked by `surfaceBand5Mask`) and
    no df 2..18 surface token, specific/generic/rare
    backtick token or thEmit code.  The token-less
    remainder is the ambiguous overflow channel
    whatever the clause side's coding (that channel
    has no coded-side gate), so unlike the main side
    there is no coded-side alternative here.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler31-k08.md.  The rest of the gated
    shared-surface category stays UNADJUDICATED,
    counted in the header.  A candidate is not a
    contradiction, and absence of candidates would
    not prove absence of contradiction. -/
def ambGatedBand5SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler31 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band5_block}

private def synthAmbGatedBand5Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand5Mask, 1, 0⟩

private def synthBand5SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand5Mask, 1, 0⟩

/-- Compiler round 32 gated band6-surface slice,
    ambiguous side: the both-backticked sub-tier of
    the df 39..54 band tier of the gated
    shared-surface residual left by compiler round
    31 (on the current spec the band dictionary is
    the single token K:グリフ, df 54, marked by
    `surfaceBand6Mask`).  Opposite modality, BOTH
    sides carrying a backtick object token, sharing
    a df 39..54 surface token and no df 2..38
    surface token, specific/generic/rare backtick
    token or thEmit code.  The token-less remainder
    is the ambiguous overflow channel whatever the
    clause side's coding (that channel has no
    coded-side gate), so on the current spec this is
    the whole ambiguous df 39..54 band tier.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler32-k08.md.  The rest of the
    gated shared-surface category stays
    UNADJUDICATED, counted in the header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def ambGatedBand6SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler32 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment). -/
{amb_gated_band6_block}

private def synthAmbGatedBand6Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand6Mask, 1, 0⟩

private def synthBand6SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand6Mask, 1, 0⟩

/-- Compiler round 34 gated band7-surface slice,
    ambiguous side: the both-backticked sub-tier of
    the df > 54 band tier of the gated
    shared-surface residual left by compiler round
    33 (on the current spec the band dictionary is
    the single token J:場合, df 68, marked by
    `surfaceBand7Mask`).  Opposite modality, BOTH
    sides carrying a backtick object token, sharing
    a df > 54 surface token and no df 2..54 surface
    token, specific/generic/rare backtick token or
    thEmit code.  The token-less remainder is the
    ambiguous overflow channel whatever the clause
    side's coding (that channel has no coded-side
    gate), so on the current spec this is the whole
    ambiguous df > 54 band tier.  Enumerated
    separately, not merged into the ambiguous
    overflow channel; adjudicated in
    reports/compiler34-k08.md.  The rest of the
    gated shared-surface category stays
    UNADJUDICATED, counted in the header.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def ambGatedBand7SurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.objTokenCount != 0 && b.objTokenCount != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBandMask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand2Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand3Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand4Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand5Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand6Mask) == 0
    && ((a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        &&& surfaceBand7Mask) != 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler34 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment, chunk target 100). -/
{amb_gated_band7_block}

private def synthAmbGatedBand7Surface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBand7Mask, 1, 0⟩

private def synthBand7SurfaceProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0,
   surfaceBand7Mask, 1, 0⟩

/-- Compiler round 38 gated low-surface slice,
    ambiguous side: the eligible-df 0..1 layer of the
    ambiguous gated shared-surface residual left by
    compiler round 37.  Opposite modality, sharing an
    eligible-df 0..1 surface token (marked by
    `gatedLowSurfaceTokenMask` over the bounded
    dictionary `gatedLowSurfaceTokenNames`), sharing
    no df >= 2 surface token, specific/generic/rare
    backtick token or thEmit code.  A pair sharing a
    df 2..5 token is in the weak-surface channel or
    the compiler23 slice, a pair sharing a df > 5
    token is in a gated band slice or the ambiguous
    overflow channel, and a pair sharing a backtick
    token or thEmit code is in the strong /
    weak-generic / rare channels, so this is exactly
    the ambiguous compiler37 gated residual.
    Enumerated separately, not merged into the
    ambiguous overflow channel; adjudicated in
    reports/compiler38-k08.md.  Membership is
    df-boundary dependent at the df 1 -> 2 edge.  A
    candidate is not a contradiction, and absence of
    candidates would not prove absence of
    contradiction. -/
def ambGatedLowSurfaceConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && (a.gatedLowSurfaceTokenMask
          &&& b.gatedLowSurfaceTokenMask) != 0
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler38 chunked pair-list proof, as for the
    ambiguous overflow subset below (chunks split by
    ambiguous segment, chunk target 100). -/
{amb_gated_low_block}

/-- Compiler round 40 ambiguous share-nothing near
    slice: a non-historical ambiguous segment and an
    opposite-modality live clause sharing no surface
    token (surface, overflow and gatedLow masks all
    disjoint), no backtick object token (specific,
    generic and rare dictionaries all disjoint) and
    no thEmit code, in the same section at line
    distance 1..2.  As on the main side, the three
    surface masks jointly detect every shared surface
    token of an opposite-modality pair since
    compiler38, so this is exactly the Python
    shares_no_token proximity tier.  Enumerated
    separately; adjudicated in
    reports/compiler40-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def ambShareNothingNearConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (a.line + 1 == b.line || a.line + 2 == b.line
        || b.line + 1 == a.line || b.line + 2 == a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler round 40 Lean enumeration of the
    ambiguous compiler22 same-line share-nothing tier
    (adjudicated there): as
    ambShareNothingNearConflictPair but on the same
    spec line, with no section condition. -/
def ambShareNothingSameLineConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.line == b.line
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler40 chunked pair-list proofs, as for the
    ambiguous gated low-surface list above (chunks
    split by ambiguous segment, chunk target 25;
    chunking changes only the proof form). -/
{amb_share_nothing_near_block}

{amb_share_nothing_same_line_block}

private def synthAmbShareNothing : AClause :=
  ⟨0, (some 3), 10, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, 0, 0, 0⟩

private def synthShareNothingClause : SClause :=
  ⟨1, (some 3), 12, .mustNot, 0, false, false, false,
   0, [], [], "", 0, 0, 0, [], [], [], [], 0, 0, 0, 0⟩

/-- Non-vacuity and gate disjointness of the compiler40
    ambiguous share-nothing predicates: an ambPermit
    segment and a mustNot clause in the same section
    at line distance 2 sharing nothing fire the near
    predicate and not the same-line predicate; on one
    line they fire the same-line predicate and not
    the near predicate; a historical segment, a
    same-side (must) clause or a shared gatedLow
    token do not fire the near predicate. -/
theorem amb_share_nothing_nonvacuous :
    ambShareNothingNearConflictPair
        synthAmbShareNothing synthShareNothingClause
      = true ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing synthShareNothingClause
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 10 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 10 }}
      = false ∧
    ambShareNothingNearConflictPair
        {{ synthAmbShareNothing with historical := true }}
        synthShareNothingClause = false ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          modality := .must }} = false ∧
    ambShareNothingNearConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 41 ambiguous share-nothing distance
    3..6 slice: as ambShareNothingNearConflictPair but
    at line distance 3..6 in the same section.
    Enumerated separately; adjudicated in
    reports/compiler41-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def ambShareNothingDist36ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (a.line + 3 == b.line || a.line + 4 == b.line
        || a.line + 5 == b.line || a.line + 6 == b.line
        || b.line + 3 == a.line || b.line + 4 == a.line
        || b.line + 5 == a.line || b.line + 6 == a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler41 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_mid_block}

/-- Non-vacuity and gate disjointness of the compiler41
    ambiguous share-nothing distance 3..6 predicate:
    an ambPermit segment and a mustNot clause in the
    same section at line distance 4 sharing nothing
    fire it and not the near or same-line predicates;
    distance 2, distance 7, a historical segment, a
    same-side (must) clause or a shared gatedLow
    token do not fire it. -/
theorem amb_share_nothing_dist36_nonvacuous :
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 14 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 14 }}
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 14 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing synthShareNothingClause
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 17 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with line := 14 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 14, modality := .must }} = false ∧
    ambShareNothingDist36ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 14, gatedLowSurfaceTokenMask := 1 }}
      = false := by
  decide

/-- Compiler round 42 ambiguous share-nothing distance
    7..20 slice: as ambShareNothingNearConflictPair but
    at line distance 7..20 in the same section (the
    distance test uses truncated Nat subtraction in
    both directions, as in the main predicate).
    Enumerated separately; adjudicated in
    reports/compiler42-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def ambShareNothingDist720ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((7 <= a.line - b.line && a.line - b.line <= 20)
        || (7 <= b.line - a.line
            && b.line - a.line <= 20))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler42 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_far720_block}

/-- Non-vacuity and gate disjointness of the compiler42
    ambiguous share-nothing distance 7..20 predicate:
    an ambPermit segment and a mustNot clause in the
    same section at line distance 8 sharing nothing
    fire it and not the near, same-line or distance
    3..6 predicates; distance 6, distance 21, a
    historical segment, a same-side (must) clause or a
    shared gatedLow token do not fire it. -/
theorem amb_share_nothing_dist720_nonvacuous :
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 18 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 18 }}
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 18 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 18 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 16 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 31 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with line := 18 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 18, modality := .must }} = false ∧
    ambShareNothingDist720ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 18, gatedLowSurfaceTokenMask := 1 }}
      = false := by
  decide

/-- Compiler round 43 ambiguous share-nothing distance
    21..34 slice: as ambShareNothingNearConflictPair
    but at line distance 21..34 in the same section
    (the distance test uses truncated Nat subtraction
    in both directions, as in the main predicate).
    Enumerated separately; adjudicated in
    reports/compiler43-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def ambShareNothingDist2134ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((21 <= a.line - b.line && a.line - b.line <= 34)
        || (21 <= b.line - a.line
            && b.line - a.line <= 34))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler43 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_far2134_block}

/-- Non-vacuity and gate disjointness of the compiler43
    ambiguous share-nothing distance 21..34 predicate:
    an ambPermit segment and a mustNot clause in the
    same section at line distance 25 sharing nothing
    fire it and not the near, same-line, distance
    3..6 or distance 7..20 predicates; distance 20,
    distance 35, a historical segment, a same-side
    (must) clause or a shared gatedLow token do not
    fire it. -/
theorem amb_share_nothing_dist2134_nonvacuous :
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 30 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 45 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, modality := .must }} = false ∧
    ambShareNothingDist2134ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 35, gatedLowSurfaceTokenMask := 1 }}
      = false := by
  decide

/-- Compiler round 44 ambiguous share-nothing distance
    35..60 slice: as ambShareNothingNearConflictPair
    but at line distance 35..60 in the same section
    (the distance test uses truncated Nat subtraction
    in both directions, as in the main predicate).
    Enumerated separately; adjudicated in
    reports/compiler44-k08.md.  Membership uses no df
    threshold.  A candidate is not a contradiction,
    and absence of candidates would not prove absence
    of contradiction. -/
def ambShareNothingDist3560ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && ((35 <= a.line - b.line && a.line - b.line <= 60)
        || (35 <= b.line - a.line
            && b.line - a.line <= 60))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler44 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_far3560_block}

/-- Non-vacuity and gate disjointness of the compiler44
    ambiguous share-nothing distance 35..60
    predicate: an ambPermit segment and a mustNot
    clause in the same section at line distance 45
    sharing nothing fire it and not the near,
    same-line, distance 3..6, distance 7..20 or
    distance 21..34 predicates; distance 34, distance
    61, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire
    it. -/
theorem amb_share_nothing_dist3560_nonvacuous :
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 44 }}
      = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist3560ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with line := 55 }}
      = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 55, modality := .must }} = false ∧
    ambShareNothingDist3560ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 55, gatedLowSurfaceTokenMask := 1 }}
      = false := by
  decide


/-- Compiler round 45 ambiguous share-nothing distance
    >= 61 slice: as ambShareNothingNearConflictPair
    but at line distance >= 61 in the same section
    (the distance test uses truncated Nat subtraction
    in both directions, as in the main predicate),
    exhausting the ambiguous share-nothing
    same-section category.  Enumerated separately;
    adjudicated in reports/compiler45-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDist61PlusConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && a.secIdx == b.secIdx
    && (61 <= a.line - b.line || 61 <= b.line - a.line)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler45 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_far61plus_block}

/-- Non-vacuity and gate disjointness of the compiler45
    ambiguous share-nothing distance >= 61
    predicate: an ambPermit segment and a mustNot
    clause in the same section at line distance 61
    sharing nothing fire it and not the near,
    same-line, distance 3..6, distance 7..20,
    distance 21..34 or distance 35..60 predicates;
    distance 60, a historical segment, a same-side
    (must) clause or a shared gatedLow token do not
    fire it. -/
theorem amb_share_nothing_dist61plus_nonvacuous :
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 70 }}
      = false ∧
    ambShareNothingDist61PlusConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with line := 71 }}
      = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 71, modality := .must }} = false ∧
    ambShareNothingDist61PlusConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 71, gatedLowSurfaceTokenMask := 1 }}
      = false := by
  decide

/-- Compiler round 46 ambiguous share-nothing
    different-section distance 1..20 slice: as
    ambShareNothingNearConflictPair but in different
    sections at line distance 1..20 (the distance test
    uses truncated Nat subtraction in both directions,
    as in the main predicate).  Enumerated separately;
    adjudicated in reports/compiler46-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiffNear20ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((1 <= a.line - b.line && a.line - b.line <= 20)
        || (1 <= b.line - a.line
            && b.line - a.line <= 20))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler46 chunked pair-list proof, as for the
    ambiguous near list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_near20_block}

/-- Non-vacuity and gate disjointness of the compiler46
    ambiguous share-nothing different-section distance
    1..20 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 2 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60 or distance
    >= 61 predicates; the same section, distance 21,
    the same line, a historical segment, a same-side
    (must) clause or a shared gatedLow token do not
    fire it. -/
theorem amb_share_nothing_diff_near20_nonvacuous :
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing synthShareNothingClause
      = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 31, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          secIdx := (some 4), modality := .must }}
      = false ∧
    ambShareNothingDiffNear20ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 47 ambiguous share-nothing
    different-section distance 21..34 slice: as
    ambShareNothingDiffNear20ConflictPair but at line
    distance 21..34 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler47-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff2134ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((21 <= a.line - b.line && a.line - b.line <= 34)
        || (21 <= b.line - a.line
            && b.line - a.line <= 34))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler47 chunked pair-list proof, as for the
    ambiguous diff-near20 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_2134_block}

/-- Non-vacuity and gate disjointness of the compiler47
    ambiguous share-nothing different-section distance
    21..34 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 25 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61 or different-section distance 1..20
    predicates; the same section, distance 20,
    distance 35, the same line, a historical segment,
    a same-side (must) clause or a shared gatedLow
    token do not fire it. -/
theorem amb_share_nothing_diff_2134_nonvacuous :
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 35 }}
      = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 30, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 45, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff2134ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 35, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 48 ambiguous share-nothing
    different-section distance 35..44 slice: as
    ambShareNothingDiff2134ConflictPair but at line
    distance 35..44 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler48-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff3544ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((35 <= a.line - b.line && a.line - b.line <= 44)
        || (35 <= b.line - a.line
            && b.line - a.line <= 44))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler48 chunked pair-list proof, as for the
    ambiguous diff-2134 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_3544_block}

/-- Non-vacuity and gate disjointness of the compiler48
    ambiguous share-nothing different-section distance
    35..44 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 40 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20 or
    different-section distance 21..34 predicates; the
    same section, distance 34, distance 45, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_3544_nonvacuous :
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 50 }}
      = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 44, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 55, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff3544ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 50, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 49 ambiguous share-nothing
    different-section distance 45..54 slice: as
    ambShareNothingDiff3544ConflictPair but at line
    distance 45..54 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler49-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff4554ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((45 <= a.line - b.line && a.line - b.line <= 54)
        || (45 <= b.line - a.line
            && b.line - a.line <= 54))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler49 chunked pair-list proof, as for the
    ambiguous diff-3544 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_4554_block}

/-- Non-vacuity and gate disjointness of the compiler49
    ambiguous share-nothing different-section distance
    45..54 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 50 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34 or
    different-section distance 35..44 predicates; the
    same section, distance 44, distance 55, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_4554_nonvacuous :
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 60 }}
      = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 54, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 65, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff4554ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 60, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 50 ambiguous share-nothing
    different-section distance 55..63 slice: as
    ambShareNothingDiff4554ConflictPair but at line
    distance 55..63 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler50-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff5563ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((55 <= a.line - b.line && a.line - b.line <= 63)
        || (55 <= b.line - a.line
            && b.line - a.line <= 63))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler50 chunked pair-list proof, as for the
    ambiguous diff-3544 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_5563_block}

/-- Non-vacuity and gate disjointness of the compiler50
    ambiguous share-nothing different-section distance
    55..63 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 60 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34 or
    different-section distance 35..44 or
    different-section distance 45..54 predicates; the
    same section, distance 54, distance 64, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_5563_nonvacuous :
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 70 }}
      = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 64, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 74, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff5563ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 70, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide


/-- Compiler round 51 ambiguous share-nothing
    different-section distance 64..71 slice: as
    ambShareNothingDiff5563ConflictPair but at line
    distance 64..71 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler51-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff6471ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((64 <= a.line - b.line && a.line - b.line <= 71)
        || (64 <= b.line - a.line
            && b.line - a.line <= 71))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler51 chunked pair-list proof, as for the
    ambiguous diff-5563 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_6471_block}

/-- Non-vacuity and gate disjointness of the compiler51
    ambiguous share-nothing different-section distance
    64..71 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 68 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54 or
    different-section distance 55..63 predicates; the
    same section, distance 63, distance 72, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_6471_nonvacuous :
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 78 }}
      = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 73, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 82, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff6471ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 78, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide


/-- Compiler round 52 ambiguous share-nothing
    different-section distance 72..79 slice: as
    ambShareNothingDiff6471ConflictPair but at line
    distance 72..79 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler52-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff7279ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((72 <= a.line - b.line && a.line - b.line <= 79)
        || (72 <= b.line - a.line
            && b.line - a.line <= 79))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler52 chunked pair-list proof, as for the
    ambiguous diff-6471 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_7279_block}

/-- Non-vacuity and gate disjointness of the compiler52
    ambiguous share-nothing different-section distance
    64..71 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 75 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63 or
    different-section distance 64..71 predicates; the
    same section, distance 71, distance 80, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_7279_nonvacuous :
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 85 }}
      = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 81, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 90, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff7279ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 85, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 53 ambiguous share-nothing
    different-section distance 80..86 slice: as
    ambShareNothingDiff7279ConflictPair but at line
    distance 80..86 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler53-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff8086ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((80 <= a.line - b.line && a.line - b.line <= 86)
        || (80 <= b.line - a.line
            && b.line - a.line <= 86))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler52 chunked pair-list proof, as for the
    ambiguous diff-7279 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_8086_block}

/-- Non-vacuity and gate disjointness of the compiler53
    ambiguous share-nothing different-section distance
    80..86 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 83 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63 or
    different-section distance 64..71 or
    different-section distance 72..79 predicates; the
    same section, distance 79, distance 87, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_8086_nonvacuous :
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 93 }}
      = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 89, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 97, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff8086ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 93, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide


/-- Compiler round 54 ambiguous share-nothing
    different-section distance 87..95 slice: as
    ambShareNothingDiff8086ConflictPair but at line
    distance 87..95 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler54-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff8795ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((87 <= a.line - b.line && a.line - b.line <= 95)
        || (87 <= b.line - a.line
            && b.line - a.line <= 95))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler54 chunked pair-list proof, as for the
    ambiguous diff-8086 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_8795_block}

/-- Non-vacuity and gate disjointness of the compiler54
    ambiguous share-nothing different-section distance
    87..95 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 91 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79 or
    different-section distance 80..86 predicates; the
    same section, distance 86, distance 96, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_8795_nonvacuous :
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 101 }}
      = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 96, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 106, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff8795ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 101, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 55 ambiguous share-nothing
    different-section distance 96..104 slice: as
    ambShareNothingDiff8795ConflictPair but at line
    distance 96..104 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler55-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff96104ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((96 <= a.line - b.line && a.line - b.line <= 104)
        || (96 <= b.line - a.line
            && b.line - a.line <= 104))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler55 chunked pair-list proof, as for the
    ambiguous diff-8795 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_96104_block}

/-- Non-vacuity and gate disjointness of the compiler55
    ambiguous share-nothing different-section distance
    96..104 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 100 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86 or
    different-section distance 87..95 predicates; the
    same section, distance 95, distance 105, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_96104_nonvacuous :
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 110 }}
      = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 105, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 115, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff96104ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 110, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 56 ambiguous share-nothing
    different-section distance 105..112 slice: as
    ambShareNothingDiff96104ConflictPair but at line
    distance 105..112 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler56-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff105112ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((105 <= a.line - b.line && a.line - b.line <= 112)
        || (105 <= b.line - a.line
            && b.line - a.line <= 112))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler56 chunked pair-list proof, as for the
    ambiguous diff-96104 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_105112_block}

/-- Non-vacuity and gate disjointness of the compiler56
    ambiguous share-nothing different-section distance
    105..112 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 108 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95 or
    different-section distance 96..104 predicates; the
    same section, distance 104, distance 113, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_105112_nonvacuous :
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 118 }}
      = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 114, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 123, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff105112ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 118, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 57 ambiguous share-nothing
    different-section distance 113..121 slice: as
    ambShareNothingDiff105112ConflictPair but at line
    distance 113..121 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler57-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff113121ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((113 <= a.line - b.line && a.line - b.line <= 121)
        || (113 <= b.line - a.line
            && b.line - a.line <= 121))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler57 chunked pair-list proof, as for the
    ambiguous diff-105112 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_113121_block}

/-- Non-vacuity and gate disjointness of the compiler57
    ambiguous share-nothing different-section distance
    113..121 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 117 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112 predicates; the
    same section, distance 112, distance 122, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_113121_nonvacuous :
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 127 }}
      = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 122, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 132, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff113121ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 127, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 58 ambiguous share-nothing
    different-section distance 122..130 slice: as
    ambShareNothingDiff122130ConflictPair but at line
    distance 122..130 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler58-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff122130ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((122 <= a.line - b.line && a.line - b.line <= 130)
        || (122 <= b.line - a.line
            && b.line - a.line <= 130))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler58 chunked pair-list proof, as for the
    ambiguous diff-122130 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_122130_block}

/-- Non-vacuity and gate disjointness of the compiler58
    ambiguous share-nothing different-section distance
    122..130 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 126 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112 or
    different-section distance 122..130 predicates; the
    same section, distance 121, distance 131, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_122130_nonvacuous :
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 136 }}
      = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 131, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 141, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff122130ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 136, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 59 ambiguous share-nothing
    different-section distance 131..139 slice: as
    ambShareNothingDiff122130ConflictPair but at line
    distance 131..139 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler59-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff131139ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((131 <= a.line - b.line && a.line - b.line <= 139)
        || (131 <= b.line - a.line
            && b.line - a.line <= 139))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler59 chunked pair-list proof, as for the
    ambiguous diff-131139 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_131139_block}

/-- Non-vacuity and gate disjointness of the compiler59
    ambiguous share-nothing different-section distance
    131..139 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 135 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121 or
    different-section distance 122..130 predicates; the
    same section, distance 130, distance 140, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_131139_nonvacuous :
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 145 }}
      = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 140, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 150, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff131139ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 145, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 62 ambiguous share-nothing
    different-section distance 140..151 slice: as
    ambShareNothingDiff140151ConflictPair but at line
    distance 140..151 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler62-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff140151ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((140 <= a.line - b.line && a.line - b.line <= 151)
        || (140 <= b.line - a.line
            && b.line - a.line <= 151))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler62 chunked pair-list proof, as for the
    ambiguous diff-140151 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_140151_block}

/-- Non-vacuity and gate disjointness of the compiler62
    ambiguous share-nothing different-section distance
    140..151 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 145 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139 predicates; the
    same section, distance 139, distance 152, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_140151_nonvacuous :
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 155 }}
      = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 149, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 162, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff140151ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 155, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 63 ambiguous share-nothing
    different-section distance 152..161 slice: as
    ambShareNothingDiff152161ConflictPair but at line
    distance 152..161 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler63-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff152161ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((152 <= a.line - b.line && a.line - b.line <= 161)
        || (152 <= b.line - a.line
            && b.line - a.line <= 161))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler63 chunked pair-list proof, as for the
    ambiguous diff-152161 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_152161_block}

/-- Non-vacuity and gate disjointness of the compiler63
    ambiguous share-nothing different-section distance
    152..161 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 156 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139 or
    different-section distance 140..151 predicates; the
    same section, distance 151, distance 162, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_152161_nonvacuous :
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 166 }}
      = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 161, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 172, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff152161ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 166, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 64 ambiguous share-nothing
    different-section distance 162..169 slice: as
    ambShareNothingDiff162169ConflictPair but at line
    distance 162..169 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler64-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff162169ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((162 <= a.line - b.line && a.line - b.line <= 169)
        || (162 <= b.line - a.line
            && b.line - a.line <= 169))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler64 chunked pair-list proof, as for the
    ambiguous diff-162169 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_162169_block}

/-- Non-vacuity and gate disjointness of the compiler64
    ambiguous share-nothing different-section distance
    162..169 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 165 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151 or
    different-section distance 152..161 predicates; the
    same section, distance 161, distance 170, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_162169_nonvacuous :
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 175 }}
      = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 171, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 180, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff162169ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 175, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 65 ambiguous share-nothing
    different-section distance 170..176 slice: as
    ambShareNothingDiff170176ConflictPair but at line
    distance 170..176 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler65-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff170176ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((170 <= a.line - b.line && a.line - b.line <= 176)
        || (170 <= b.line - a.line
            && b.line - a.line <= 176))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler65 chunked pair-list proof, as for the
    ambiguous diff-170176 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_170176_block}

/-- Non-vacuity and gate disjointness of the compiler65
    ambiguous share-nothing different-section distance
    170..176 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 173 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151,
    different-section distance 152..161 or
    different-section distance 162..169 predicates; the
    same section, distance 169, distance 177, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_170176_nonvacuous :
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 183 }}
      = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 179, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 187, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff170176ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 183, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

/-- Compiler round 66 ambiguous share-nothing
    different-section distance 177..183 slice: as
    ambShareNothingDiff177183ConflictPair but at line
    distance 177..183 (the distance test uses truncated
    Nat subtraction in both directions, as in the
    main predicate).  Enumerated separately;
    adjudicated in reports/compiler66-k08.md.
    Membership uses no df threshold.  A candidate is
    not a contradiction, and absence of candidates
    would not prove absence of contradiction. -/
def ambShareNothingDiff177183ConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && a.secIdx.isSome && b.secIdx.isSome
    && a.secIdx != b.secIdx
    && ((177 <= a.line - b.line && a.line - b.line <= 183)
        || (177 <= b.line - a.line
            && b.line - a.line <= 183))
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) == 0
    && (a.gatedLowSurfaceTokenMask
        &&& b.gatedLowSurfaceTokenMask) == 0
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler66 chunked pair-list proof, as for the
    ambiguous diff-177183 list above (chunks split by
    ambiguous segment, chunk target 25; chunking
    changes only the proof form). -/
{amb_share_nothing_diff_177183_block}

/-- Non-vacuity and gate disjointness of the compiler66
    ambiguous share-nothing different-section distance
    177..183 predicate: an ambPermit segment and a
    mustNot clause in different sections at line
    distance 180 sharing nothing fire it and not the
    near, same-line, distance 3..6, distance 7..20,
    distance 21..34, distance 35..60, distance
    >= 61, different-section distance 1..20,
    different-section distance 21..34,
    different-section distance 35..44,
    different-section distance 45..54,
    different-section distance 55..63,
    different-section distance 64..71,
    different-section distance 72..79,
    different-section distance 80..86,
    different-section distance 87..95,
    different-section distance 96..104 or
    different-section distance 105..112,
    different-section distance 113..121,
    different-section distance 122..130 or
    different-section distance 131..139,
    different-section distance 140..151,
    different-section distance 152..161 or
    different-section distance 162..169 or
    different-section distance 177..183 predicates; the
    same section, distance 176, distance 184, the same
    line, a historical segment, a same-side (must)
    clause or a shared gatedLow token do not fire it. -/
theorem amb_share_nothing_diff_177183_nonvacuous :
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = true ∧
    ambShareNothingNearConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingSameLineConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDist36ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDist720ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDist2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDist3560ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDist61PlusConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiffNear20ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff2134ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff3544ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff4554ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff5563ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff6471ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff7279ConflictPair
        synthShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8086ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff8795ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff96104ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff105112ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff113121ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff122130ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff131139ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff140151ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff152161ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff162169ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff170176ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with line := 190 }}
      = false ∧
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 186, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 194, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 10, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff177183ConflictPair
        {{ synthAmbShareNothing with historical := true }}
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4) }} = false ∧
    ambShareNothingDiff177183ConflictPair
        synthAmbShareNothing
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4),
          modality := .must }} = false ∧
    ambShareNothingDiff177183ConflictPair
        {{ synthAmbShareNothing with
          gatedLowSurfaceTokenMask := 1 }}
        {{ synthShareNothingClause with
          line := 190, secIdx := (some 4),
          gatedLowSurfaceTokenMask := 1 }} = false := by
  decide

private def synthAmbGatedLowSurface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, 0, 1, 1⟩

private def synthGatedLowSurfaceClause : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [],
   [], "", 0, 0, 0, [], [], [], [], 0, 0, 1, 1⟩

/-- Round 11 ambiguous overflow-subset candidate
    predicate: opposite modality, at least one token-less
    side, sharing only df > 5 surface tokens (no df 2..5
    surface token, no specific/generic/rare backtick token
    or thEmit code), with an overflow signal
    (band/multi/line/section/adjband/adjword).  Disjoint
    from the strong /
    weak-generic / rare / weak-surface channels by
    construction.  A candidate is not a contradiction;
    the non-signal overflow residual remains
    UNADJUDICATED. -/
def ambSurfaceOverflowSubsetConflictPair (a : AClause)
    (b : SClause) : Bool :=
  !a.historical && !b.mention && !b.historical
    && ambOpposite a.ambKind b.modality
    && (a.objTokenCount == 0 || b.objTokenCount == 0)
    && (a.surfaceTokenMask &&& b.surfaceTokenMask) == 0
    && (a.surfaceOverflowTokenMask
        &&& b.surfaceOverflowTokenMask) != 0
    && surfaceOverflowSignal
        (a.surfaceOverflowTokenMask
          &&& b.surfaceOverflowTokenMask)
        (a.line == b.line)
        (a.secIdx.isSome && a.secIdx == b.secIdx)
    && !a.specificObjTokens.any
        (fun t => t ∈ b.specificObjTokens)
    && !a.genericObjTokens.any
        (fun t => t ∈ b.genericObjTokens)
    && !a.rareObjTokens.any (fun t => t ∈ b.rareObjTokens)
    && !a.thEmit.any (fun th => th ∈ b.thEmit)

/-- Compiler21 chunked pair-list proof, as for the main
    subset above (chunks split by ambiguous segment). -/
{amb_overflow_subset_block}


/-- Non-vacuity and gate disjointness of the compiler38
    gated low-surface predicates: a coded pair sharing
    only a gated low token fires the main predicate
    (backticked or token-less on either side) and not
    the df > 54 band predicates; sharing a df 2..5
    token, a df > 5 overflow token, a rare backtick
    token or a thEmit code, disjoint low masks, a
    mention/historical side or the same modality moves
    the pair out of the slice; the ambiguous predicate
    fires on the opposite-modality witness and not on
    a df >= 2 sharing or same-side pair. -/
theorem gated_low_surface_nonvacuous :
    gatedLowSurfaceConflictPair synthGatedLowSurfaceDuty
        synthGatedLowSurfaceProhib = true ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          objTokenCount := 0, thMention := [] }}
        {{ synthGatedLowSurfaceProhib with
          objTokenCount := 1, thMention := [] }}
        = true ∧
    gatedBand7MustNotCodedSurfaceConflictPair
        synthGatedLowSurfaceDuty
        synthGatedLowSurfaceProhib = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          surfaceTokenMask := 1 }}
        {{ synthGatedLowSurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          surfaceOverflowTokenMask := surfaceBand7Mask }}
        {{ synthGatedLowSurfaceProhib with
          surfaceOverflowTokenMask := surfaceBand7Mask }}
        = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          gatedLowSurfaceTokenMask := 2 }}
        synthGatedLowSurfaceProhib = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          rareObjTokens := [0] }}
        {{ synthGatedLowSurfaceProhib with
          rareObjTokens := [0] }} = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          thEmit := [9] }}
        {{ synthGatedLowSurfaceProhib with
          thEmit := [9] }} = false ∧
    gatedLowSurfaceConflictPair
        {{ synthGatedLowSurfaceDuty with
          mention := true }}
        synthGatedLowSurfaceProhib = false ∧
    gatedLowSurfaceConflictPair synthGatedLowSurfaceDuty
        synthGatedLowSurfaceDuty = false ∧
    ambGatedLowSurfaceConflictPair
        synthAmbGatedLowSurface
        synthGatedLowSurfaceClause = true ∧
    ambGatedLowSurfaceConflictPair
        {{ synthAmbGatedLowSurface with
          surfaceTokenMask := 1 }}
        {{ synthGatedLowSurfaceClause with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedLowSurfaceConflictPair
        {{ synthAmbGatedLowSurface with
          surfaceOverflowTokenMask := surfaceBandMask }}
        {{ synthGatedLowSurfaceClause with
          surfaceOverflowTokenMask := surfaceBandMask }}
        = false ∧
    ambGatedLowSurfaceConflictPair
        {{ synthAmbGatedLowSurface with
          gatedLowSurfaceTokenMask := 2 }}
        synthGatedLowSurfaceClause = false ∧
    ambGatedLowSurfaceConflictPair
        synthAmbGatedLowSurface
        {{ synthGatedLowSurfaceClause with
          modality := .must }} = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler27
    ambiguous gated band-surface predicate: a
    both-backticked pair sharing a df 6..8 band token
    (and no df 2..5 token) fires it and not the
    weak-surface, gated-surface or ambiguous overflow
    subset predicates; making the segment token-less
    moves it to the ambiguous overflow subset (band
    signal) and out of this slice, even with a coded
    segment side; sharing a df 2..5 token or a thEmit
    code moves the pair out of the slice. -/
theorem amb_gated_band_surface_nonvacuous :
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBandSurface
        synthBandSurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBandSurface
        synthBandSurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBandSurface
        synthBandSurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBandSurface
        synthBandSurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBandSurface with
          objTokenCount := 0, thMention := [7] }}
        synthBandSurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBandSurface with
          objTokenCount := 0, thMention := [7] }}
        synthBandSurfaceProhib = true ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBandSurface with
          surfaceTokenMask := 1 }}
        {{ synthBandSurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBandSurface with
          thEmit := [9] }}
        {{ synthBandSurfaceProhib with
          thEmit := [9] }} = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler28
    ambiguous gated band2-surface predicate: a
    both-backticked pair sharing a df 9..11 band token
    (and no df 2..8 token) fires it and not the
    weak-surface, gated-surface, gated band-surface
    or ambiguous overflow subset predicates; making
    the segment token-less moves it to the ambiguous
    overflow subset (adjband signal) and out of this
    slice, even with a coded segment side; sharing a
    df 2..5 token, a df 6..8 token or a thEmit code
    moves the pair out of the slice. -/
theorem amb_gated_band2_surface_nonvacuous :
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand2Surface
        synthBand2SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand2Surface
        synthBand2SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand2Surface
        synthBand2SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand2Surface
        synthBand2SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand2Surface
        synthBand2SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand2Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand2SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand2Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand2SurfaceProhib = true ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand2Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand2SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand2Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
        {{ synthBand2SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand2Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
        {{ synthBand2SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand2Mask }}
      = true ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand2Surface with
          thEmit := [9] }}
        {{ synthBand2SurfaceProhib with
          thEmit := [9] }} = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler29
    ambiguous gated band3-surface predicate: a
    both-backticked pair sharing a df 12..16 band
    token (and no df 2..11 token) fires it and not the
    weak-surface, gated-surface, gated band-surface,
    gated band2-surface or ambiguous overflow subset
    predicates; making the segment token-less moves it
    to the ambiguous overflow subset (adjband signal)
    and out of this slice, even with a coded segment
    side; sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token or a thEmit code moves the pair out
    of the slice. -/
theorem amb_gated_band3_surface_nonvacuous :
    ambGatedBand3SurfaceConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand3Surface
        synthBand3SurfaceProhib = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand3SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand3Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand3SurfaceProhib = true ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand3SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
        {{ synthBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
        {{ synthBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand3Mask }}
      = true ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
        {{ synthBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
      = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
        {{ synthBand3SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand3Mask }}
      = true ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand3Surface with
          thEmit := [9] }}
        {{ synthBand3SurfaceProhib with
          thEmit := [9] }} = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler30
    ambiguous gated band4-surface predicate: a
    both-backticked pair sharing a df 17..18 band
    token (and no df 2..16 token) fires it and not the
    weak-surface, gated-surface, gated band-surface,
    gated band2-surface, gated band3-surface or
    ambiguous overflow subset predicates; making the
    segment token-less moves it to the ambiguous
    overflow subset (adjband signal) and out of this
    slice, even with a coded segment side; sharing a
    df 2..5 token, a df 6..8 token, a df 9..11 token,
    a df 12..16 token or a thEmit code moves the pair
    out of the slice. -/
theorem amb_gated_band4_surface_nonvacuous :
    ambGatedBand4SurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambGatedBand3SurfaceConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand4Surface
        synthBand4SurfaceProhib = false ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand4SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand4Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand4SurfaceProhib = true ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand4SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand4Mask }}
      = true ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
      = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand4Mask }}
      = true ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
      = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
        {{ synthBand4SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand4Mask }}
      = true ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand4Surface with
          thEmit := [9] }}
        {{ synthBand4SurfaceProhib with
          thEmit := [9] }} = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler31
    ambiguous gated band5-surface predicate: a
    both-backticked pair sharing a df 19..38 band
    token (and no df 2..18 token) fires it and not the
    weak-surface, gated-surface, gated band-surface,
    gated band2-surface, gated band3-surface, gated
    band4-surface or ambiguous overflow subset
    predicates; making the segment token-less moves it
    to the ambiguous overflow subset (adjband signal)
    and out of this slice, even with a coded segment
    side; sharing a df 2..5 token, a df 6..8 token, a
    df 9..11 token, a df 12..16 token, a df 17..18
    token or a thEmit code moves the pair out of the
    slice. -/
theorem amb_gated_band5_surface_nonvacuous :
    ambGatedBand5SurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedBand3SurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedBand4SurfaceConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand5Surface
        synthBand5SurfaceProhib = false ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand5SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand5Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand5SurfaceProhib = true ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand5SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand5Mask }}
      = true ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
      = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand5Mask }}
      = true ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
      = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand5Mask }}
      = true ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
      = false ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
        {{ synthBand5SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand5Mask }}
      = true ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand5Surface with
          thEmit := [9] }}
        {{ synthBand5SurfaceProhib with
          thEmit := [9] }} = false := by
  decide



/-- Non-vacuity and gate disjointness of the compiler32
    ambiguous gated band6-surface predicate: a
    both-backticked pair sharing a df 39..54 band
    token (and no df 2..38 token) fires it and not
    the weak-surface, gated-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface or ambiguous overflow subset
    predicates; making the segment token-less moves
    it to the ambiguous overflow subset (adjword
    signal) and out of this slice, even with a coded
    segment side; sharing a df 2..5 token, a df 6..8
    token, a df 9..11 token, a df 12..16 token, a
    df 17..18 token, a df 19..38 token or a thEmit
    code moves the pair out of the slice. -/
theorem amb_gated_band6_surface_nonvacuous :
    ambGatedBand6SurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBand3SurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBand4SurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBand5SurfaceConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand6Surface
        synthBand6SurfaceProhib = false ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand6SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand6Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand6SurfaceProhib = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand6SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand6Mask }}
      = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand6Mask }}
      = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand6Mask }}
      = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = false ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand6Mask }}
      = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = false ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
        {{ synthBand6SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand6Mask }}
      = true ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand6Surface with
          thEmit := [9] }}
        {{ synthBand6SurfaceProhib with
          thEmit := [9] }} = false := by
  decide


/-- Non-vacuity and gate disjointness of the compiler34
    ambiguous gated band7-surface predicate: a
    both-backticked pair sharing a df > 54 band
    token (and no df 2..54 token) fires it and not
    the weak-surface, gated-surface, gated
    band-surface, gated band2-surface, gated
    band3-surface, gated band4-surface, gated
    band5-surface, gated band6-surface or ambiguous
    overflow subset predicates; making the segment
    token-less moves it to the ambiguous overflow
    subset (adjword signal) and out of this slice,
    even with a coded segment side; sharing a
    df 2..5 token, a df 6..8 token, a df 9..11
    token, a df 12..16 token, a df 17..18 token, a
    df 19..38 token, a df 39..54 token or a thEmit
    code moves the pair out of the slice. -/
theorem amb_gated_band7_surface_nonvacuous :
    ambGatedBand7SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = true ∧
    ambWeakSurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedSurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBandSurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand2SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand3SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand4SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand5SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand6SurfaceConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbGatedBand7Surface
        synthBand7SurfaceProhib = false ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand7SurfaceProhib = false ∧
    ambSurfaceOverflowSubsetConflictPair
        {{ synthAmbGatedBand7Surface with
          objTokenCount := 0, thMention := [7] }}
        synthBand7SurfaceProhib = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceTokenMask := 1 }}
        {{ synthBand7SurfaceProhib with
          surfaceTokenMask := 1 }} = false ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBandSurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBandMask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBand2SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand2Mask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBand3SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand3Mask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBand4SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand4Mask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBand5SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand5Mask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = false ∧
    ambGatedBand6SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
        {{ synthBand7SurfaceProhib with
          surfaceOverflowTokenMask :=
            surfaceBand6Mask ||| surfaceBand7Mask }}
      = true ∧
    ambGatedBand7SurfaceConflictPair
        {{ synthAmbGatedBand7Surface with
          thEmit := [9] }}
        {{ synthBand7SurfaceProhib with
          thEmit := [9] }} = false := by
  decide


private def synthAmbWeakGeneric : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [0], [], 0, 0, 1, 0⟩

private def synthAmbRare : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [0], 0, 0, 1, 0⟩

private def synthRareProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [], [],
   "", 0, 0, 0, [], [], [], [0], 0, 0, 1, 0⟩

private def synthAmbWeakSurface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 1, 0, 0, 0⟩

private def synthAmbGatedSurface : AClause :=
  ⟨0, none, 0, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 1, 0, 1, 0⟩

/-- Non-vacuity and channel disjointness of the round-10
    predicates on planted witnesses. -/
theorem amb_weak_nonvacuous :
    ambWeakGenericConflictPair synthAmbWeakGeneric
        synthGenericProhib = true ∧
    ambConflictPair synthAmbWeakGeneric
        synthGenericProhib = false ∧
    ambRareConflictPair synthAmbRare synthRareProhib
        = true ∧
    ambWeakGenericConflictPair synthAmbRare
        synthRareProhib = false ∧
    ambWeakSurfaceConflictPair synthAmbWeakSurface
        synthSurfaceProhib = true ∧
    ambWeakSurfaceConflictPair synthAmbWeakGeneric
        synthGenericProhib = false := by
  decide

/-- Non-vacuity and gate disjointness of the compiler23
    gated-surface predicates: a both-backticked pair
    sharing a df 2..5 surface token fires the gated
    predicate and not the token-less surface predicate
    (main and ambiguous), and making one side token-less
    moves it back to the surface predicate and out of
    the gated one. -/
theorem gated_surface_nonvacuous :
    gatedSurfaceConflictPair synthGatedSurfaceDuty
        synthSurfaceProhib = true ∧
    surfaceConflictPair synthGatedSurfaceDuty
        synthSurfaceProhib = false ∧
    gatedSurfaceConflictPair synthSurfaceDuty
        synthSurfaceProhib = false ∧
    surfaceConflictPair synthSurfaceDuty
        synthSurfaceProhib = true ∧
    ambGatedSurfaceConflictPair synthAmbGatedSurface
        synthSurfaceProhib = true ∧
    ambWeakSurfaceConflictPair synthAmbGatedSurface
        synthSurfaceProhib = false ∧
    ambGatedSurfaceConflictPair synthAmbWeakSurface
        synthSurfaceProhib = false ∧
    ambWeakSurfaceConflictPair synthAmbWeakSurface
        synthSurfaceProhib = true := by
  decide

private def synthOverflowBandDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBandMask, 0, 0⟩

private def synthOverflowBandProhib : SClause :=
  ⟨1, none, 1, .mustNot, 0, false, false, false, 0, [], [],
   "", 0, 0, 0, [], [], [], [], 0, surfaceBandMask, 1, 0⟩

private def synthOverflowResidualDuty : SClause :=
  ⟨0, none, 0, .must, 0, false, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, {residual_bit}, 0, 0⟩

private def synthOverflowResidualProhib : SClause :=
  ⟨1, none, 1, .mustNot, 0, false, false, false, 0, [], [],
   "", 0, 0, 0, [], [], [], [], 0, {residual_bit}, 1, 0⟩

private def synthAmbOverflowBand : AClause :=
  ⟨0, none, 2, 1, false, false, 0, [], [], "",
   0, 0, 0, [], [], [], [], 0, surfaceBandMask, 0, 0⟩

/-- Non-vacuity of the round-11/12/compiler21 predicates:
    a band-sharing pair fires (main and ambiguous), a
    single token outside the band and adjudicated masks
    (the residual shape: df >= 39, neither adjudicated
    word; the witness bit is one past the dictionary
    because no current token has that shape) on different
    lines in different (here: absent) sections does not,
    the same pair placed in one section fires on the
    round-12 section signal alone, and the signal helper
    fires on band/multi/line/section and on each
    adjudicated tier (adjband, glyph word, case word)
    separately.  The residual not firing is the stated
    UNADJUDICATED boundary, not a proof about those
    pairs. -/
theorem surface_overflow_subset_nonvacuous :
    surfaceOverflowSubsetConflictPair synthOverflowBandDuty
        synthOverflowBandProhib = true ∧
    surfaceOverflowSubsetConflictPair
        synthOverflowResidualDuty
        synthOverflowResidualProhib = false ∧
    surfaceOverflowSubsetConflictPair
        {{ synthOverflowResidualDuty with
          secIdx := some 0 }}
        {{ synthOverflowResidualProhib with
          secIdx := some 0 }} = true ∧
    ambSurfaceOverflowSubsetConflictPair
        synthAmbOverflowBand synthOverflowBandProhib
        = true ∧
    surfaceOverflowSignal surfaceBandMask false false
      = true ∧
    surfaceOverflowSignal {adjband_bit} false false
      = true ∧
    surfaceOverflowSignal {glyph_bit} false false
      = true ∧
    surfaceOverflowSignal {case_bit} false false
      = true ∧
    surfaceOverflowSignal 3 false false = true ∧
    surfaceOverflowSignal {residual_bit} true false
      = true ∧
    surfaceOverflowSignal {residual_bit} false true
      = true ∧
    surfaceOverflowSignal {residual_bit} false false
      = false := by
  decide

end NormativeSemantic71
end TrueSharp
"""
    stats = dict(n=len(clauses), counts=counts, kinds=kinds,
                 cand=cand, mention=n_mention, hist=n_hist,
                 cond=n_cond, actor=n_actor, th=n_th,
                 sections=len(sections), sha=sha,
                 changelog=changelog_line,
                 subject=n_subj, subject_multi=n_subj_multi,
                 cond_facet=n_cond_facet, cond_nums=n_cond_nums,
                 codeless=len(analysis["eligible"]),
                 specific=len(analysis["specific"]),
                 codeless_pairs=len(analysis["pairs"]),
                 generic_only=analysis["generic_only"],
                 generic_tokens=len(analysis["generic"]),
                 generic_class=gen_class,
                 tokenless=n_tokenless,
                 surface_tokens=len(analysis["surface"]),
                 surface_pairs=len(analysis["surface_pairs"]),
                 surface_class=surf_class,
                 pair_classes=pair_classes,
                 pair_subj_overlap=pair_subj_overlap,
                 pair_same_line=pair_same_line,
                 amb=len(amb), amb_counts=amb_counts,
                 amb_in_marked=amb_in_marked,
                 amb_in_mention=amb_in_mention,
                 amb_strong=len(amb_strong),
                 amb_weak_generic=amb_analysis["weak_generic"],
                 amb_weak_surface=amb_analysis["weak_surface"],
                 amb_rare=amb_analysis["rare"],
                 rare_tokens=len(analysis["rare"]),
                 amb_surface_overflow=
                 amb_analysis["surface_overflow"],
                 surface_overflow=analysis["surface_overflow"],
                 overflow_subset=
                 len(analysis["overflow_subset_pairs"]),
                 amb_overflow_subset=
                 len(amb_analysis["overflow_subset_pairs"]),
                 overflow_adjudicated=
                 len(analysis["overflow_adjudicated_pairs"]),
                 amb_overflow_adjudicated=len(
                     amb_analysis["overflow_adjudicated_pairs"]),
                 overflow_residual=
                 len(analysis["overflow_residual_pairs"]),
                 amb_overflow_residual=len(
                     amb_analysis["overflow_residual_pairs"]),
                 overflow_tokens=
                 len(analysis["surface_overflow_tokens"]),
                 band_tokens=len(analysis["surface_band_tokens"]),
                 boundary=analysis["boundary"],
                 amb_boundary=amb_analysis["boundary"],
                 gated_obj=len(gated_obj["main_pairs"]),
                 amb_gated_obj=len(gated_obj["amb_pairs"]),
                 gated_coded=len(gated_coded["main_pairs"]),
                 amb_gated_coded=len(
                     gated_coded["amb_pairs"]),
                 gated_band=len(gated_band["main_pairs"]),
                 amb_gated_band=len(
                     gated_band["amb_pairs"]),
                 gated_band2=len(
                     gated_band2["main_pairs"]),
                 amb_gated_band2=len(
                     gated_band2["amb_pairs"]),
                 gated_band3=len(
                     gated_band3["main_pairs"]),
                 amb_gated_band3=len(
                     gated_band3["amb_pairs"]),
                 gated_band4=len(
                     gated_band4["main_pairs"]),
                 amb_gated_band4=len(
                     gated_band4["amb_pairs"]),
                 gated_band5=len(
                     gated_band5["main_pairs"]),
                 amb_gated_band5=len(
                     gated_band5["amb_pairs"]),
                 gated_band6=len(
                     gated_band6["main_pairs"]),
                 amb_gated_band6=len(
                     gated_band6["amb_pairs"]),
                 gated_band6_tokenless=len(
                     gated_band6_tokenless["main_pairs"]),
                 gated_band7=len(
                     gated_band7["main_pairs"]),
                 amb_gated_band7=len(
                     gated_band7["amb_pairs"]),
                 gated_band7_must_tokenless=len(
                     gated_band7_must_tokenless[
                         "main_pairs"]),
                 gated_band7_must_coded_only=len(
                     gated_band7_must_coded_only[
                         "main_pairs"]),
                 gated_band7_mustnot_coded=len(
                     gated_band7_mustnot_coded[
                         "main_pairs"]),
                 gated_low=len(gated_low["main_pairs"]),
                 amb_gated_low=len(
                     gated_low["amb_pairs"]),
                 gated_low_tokens=len(
                     gated_low["tokens"]),
                 th_emit=len(th_emit["main_pairs"]),
                 amb_th_emit=len(th_emit["amb_pairs"]),
                 amb_th_sharing=len(
                     th_emit["amb_sharing_pairs"]),
                 marked_amb=len(marked_amb),
                 share_nothing_near=len(
                     share_nothing["main_near"]),
                 amb_share_nothing_near=len(
                     share_nothing["amb_near"]),
                 share_nothing_same_line=len(
                     share_nothing["main_same_line"]),
                 amb_share_nothing_same_line=len(
                     share_nothing["amb_same_line"]),
                 share_nothing_dist36=len(
                     share_nothing["main_mid"]),
                 amb_share_nothing_dist36=len(
                     share_nothing["amb_mid"]),
                 share_nothing_dist720=len(
                     share_nothing["main_far720"]),
                 amb_share_nothing_dist720=len(
                     share_nothing["amb_far720"]),
                 share_nothing_dist2134=len(
                     share_nothing["main_far2134"]),
                 amb_share_nothing_dist2134=len(
                     share_nothing["amb_far2134"]),
                 share_nothing_dist3560=len(
                     share_nothing["main_far3560"]),
                 amb_share_nothing_dist3560=len(
                     share_nothing["amb_far3560"]),
                 share_nothing_dist61plus=len(
                     share_nothing["main_far61plus"]),
                 amb_share_nothing_dist61plus=len(
                     share_nothing["amb_far61plus"]),
                 share_nothing_diff_near20=len(
                     share_nothing["main_diff_near20"]),
                 amb_share_nothing_diff_near20=len(
                     share_nothing["amb_diff_near20"]),
                 share_nothing_diff_2134=len(
                     share_nothing["main_diff_2134"]),
                 amb_share_nothing_diff_2134=len(
                     share_nothing["amb_diff_2134"]),
                 share_nothing_diff_3544=len(
                     share_nothing["main_diff_3544"]),
                 amb_share_nothing_diff_3544=len(
                     share_nothing["amb_diff_3544"]),
                 share_nothing_diff_4554=len(
                     share_nothing["main_diff_4554"]),
                 amb_share_nothing_diff_4554=len(
                     share_nothing["amb_diff_4554"]),
                 share_nothing_diff_5563=len(
                     share_nothing["main_diff_5563"]),
                 amb_share_nothing_diff_5563=len(
                     share_nothing["amb_diff_5563"]),
                 share_nothing_diff_6471=len(
                     share_nothing["main_diff_6471"]),
                 amb_share_nothing_diff_6471=len(
                     share_nothing["amb_diff_6471"]),
                 share_nothing_diff_7279=len(
                     share_nothing["main_diff_7279"]),
                 amb_share_nothing_diff_7279=len(
                     share_nothing["amb_diff_7279"]),
                 share_nothing_diff_8086=len(
                     share_nothing["main_diff_8086"]),
                 amb_share_nothing_diff_8086=len(
                     share_nothing["amb_diff_8086"]),
                 share_nothing_diff_8795=len(
                     share_nothing["main_diff_8795"]),
                 amb_share_nothing_diff_8795=len(
                     share_nothing["amb_diff_8795"]),
                 share_nothing_diff_96104=len(
                     share_nothing["main_diff_96104"]),
                 amb_share_nothing_diff_96104=len(
                     share_nothing["amb_diff_96104"]),
                 share_nothing_diff_105112=len(
                     share_nothing["main_diff_105112"]),
                 amb_share_nothing_diff_105112=len(
                     share_nothing["amb_diff_105112"]),
                 share_nothing_diff_113121=len(
                     share_nothing["main_diff_113121"]),
                 amb_share_nothing_diff_113121=len(
                     share_nothing["amb_diff_113121"]),
                 share_nothing_diff_122130=len(
                     share_nothing["main_diff_122130"]),
                 amb_share_nothing_diff_122130=len(
                     share_nothing["amb_diff_122130"]),
                 share_nothing_diff_131139=len(
                     share_nothing["main_diff_131139"]),
                 amb_share_nothing_diff_131139=len(
                     share_nothing["amb_diff_131139"]),
                 share_nothing_diff_140151=len(
                     share_nothing["main_diff_140151"]),
                 amb_share_nothing_diff_140151=len(
                     share_nothing["amb_diff_140151"]),
                 share_nothing_diff_152161=len(
                     share_nothing["main_diff_152161"]),
                 amb_share_nothing_diff_152161=len(
                     share_nothing["amb_diff_152161"]),
                 share_nothing_diff_162169=len(
                     share_nothing["main_diff_162169"]),
                 amb_share_nothing_diff_162169=len(
                     share_nothing["amb_diff_162169"]),
                 share_nothing_diff_170176=len(
                     share_nothing["main_diff_170176"]),
                 amb_share_nothing_diff_170176=len(
                     share_nothing["amb_diff_170176"]),
                 share_nothing_diff_177183=len(
                     share_nothing["main_diff_177183"]),
                 amb_share_nothing_diff_177183=len(
                     share_nothing["amb_diff_177183"]),
                 marked_counts=marked_counts)
    return src, stats


def main():
    spec_text = open(SPEC, encoding="utf-8").read()
    src, st = generate(spec_text)
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() \
            if os.path.exists(OUT) else ""
        if cur != src:
            print(f"FAIL semantic71 .lean is stale w.r.t. spec "
                  f"(spec sha256={st['sha']}); regenerate with "
                  "extract_semantic71.py")
            return 1
        print(f"PASS semantic71 .lean matches spec "
              f"(clauses={st['n']} counts={st['counts']} "
              f"kinds={st['kinds']} candidates={st['cand']} "
              f"subject={st['subject']} condFacet={st['cond_facet']} "
              f"codelessPairs={st['codeless_pairs']} "
              f"genericPairs={st['generic_only']} "
              f"tokenless={st['tokenless']} "
              f"surfacePairs={st['surface_pairs']} "
              f"amb={st['amb']} ambCounts={st['amb_counts']} "
              f"ambStrong={st['amb_strong']} "
              f"ambWeak={st['amb_weak_generic']}/"
              f"{st['amb_weak_surface']} "
              f"ambRare={st['amb_rare']} "
              f"overflow={st['surface_overflow']}/"
              f"{st['amb_surface_overflow']} "
              f"overflowSubset={st['overflow_subset']}/"
              f"{st['amb_overflow_subset']} "
              f"overflowAdjudicated="
              f"{st['overflow_adjudicated']}/"
              f"{st['amb_overflow_adjudicated']} "
              f"overflowResidual={st['overflow_residual']}/"
              f"{st['amb_overflow_residual']} "
              f"gatedObj={st['gated_obj']}/"
              f"{st['amb_gated_obj']} "
              f"gatedCodedSurface={st['gated_coded']}/"
              f"{st['amb_gated_coded']} "
              f"gatedBandSurface={st['gated_band']}/"
              f"{st['amb_gated_band']} "
              f"gatedBand2Surface={st['gated_band2']}/"
              f"{st['amb_gated_band2']} "
              f"gatedBand3Surface={st['gated_band3']}/"
              f"{st['amb_gated_band3']} "
              f"gatedBand4Surface={st['gated_band4']}/"
              f"{st['amb_gated_band4']} "
              f"gatedBand5Surface={st['gated_band5']}/"
              f"{st['amb_gated_band5']} "
              f"gatedBand6Surface={st['gated_band6']}/"
              f"{st['amb_gated_band6']} "
              f"gatedBand6TokenlessSurface="
              f"{st['gated_band6_tokenless']}/0 "
              f"gatedBand7Surface={st['gated_band7']}/"
              f"{st['amb_gated_band7']} "
              f"gatedBand7MustTokenlessSurface="
              f"{st['gated_band7_must_tokenless']}/0 "
              f"gatedBand7MustCodedOnlySurface="
              f"{st['gated_band7_must_coded_only']}/0 "
              f"gatedBand7MustNotCodedSurface="
              f"{st['gated_band7_mustnot_coded']}/0 "
              f"gatedLowSurface={st['gated_low']}/"
              f"{st['amb_gated_low']} "
              f"gatedLowTokens={st['gated_low_tokens']} "
              f"thEmit={st['th_emit']}/{st['amb_th_emit']} "
              f"ambThSharing={st['amb_th_sharing']} "
              f"markedAmb={st['marked_amb']} "
              f"shareNothingNear={st['share_nothing_near']}/"
              f"{st['amb_share_nothing_near']} "
              f"shareNothingSameLine="
              f"{st['share_nothing_same_line']}/"
              f"{st['amb_share_nothing_same_line']} "
              f"shareNothingDist36="
              f"{st['share_nothing_dist36']}/"
              f"{st['amb_share_nothing_dist36']} "
              f"shareNothingDist720="
              f"{st['share_nothing_dist720']}/"
              f"{st['amb_share_nothing_dist720']} "
              f"shareNothingDist2134="
              f"{st['share_nothing_dist2134']}/"
              f"{st['amb_share_nothing_dist2134']} "
              f"shareNothingDist3560="
              f"{st['share_nothing_dist3560']}/"
              f"{st['amb_share_nothing_dist3560']} "
              f"shareNothingDist61Plus="
              f"{st['share_nothing_dist61plus']}/"
              f"{st['amb_share_nothing_dist61plus']} "
              f"shareNothingDiffNear20="
              f"{st['share_nothing_diff_near20']}/"
              f"{st['amb_share_nothing_diff_near20']} "
              f"shareNothingDiff2134="
              f"{st['share_nothing_diff_2134']}/"
              f"{st['amb_share_nothing_diff_2134']} "
              f"shareNothingDiff3544="
              f"{st['share_nothing_diff_3544']}/"
              f"{st['amb_share_nothing_diff_3544']} "
              f"shareNothingDiff4554="
              f"{st['share_nothing_diff_4554']}/"
              f"{st['amb_share_nothing_diff_4554']} "
              f"shareNothingDiff5563="
              f"{st['share_nothing_diff_5563']}/"
              f"{st['amb_share_nothing_diff_5563']} "
              f"shareNothingDiff6471="
              f"{st['share_nothing_diff_6471']}/"
              f"{st['amb_share_nothing_diff_6471']} "
              f"shareNothingDiff7279="
              f"{st['share_nothing_diff_7279']}/"
              f"{st['amb_share_nothing_diff_7279']} "
              f"shareNothingDiff8086="
              f"{st['share_nothing_diff_8086']}/"
              f"{st['amb_share_nothing_diff_8086']} "
              f"shareNothingDiff8795="
              f"{st['share_nothing_diff_8795']}/"
              f"{st['amb_share_nothing_diff_8795']} "
              f"shareNothingDiff96104="
              f"{st['share_nothing_diff_96104']}/"
              f"{st['amb_share_nothing_diff_96104']} "
              f"shareNothingDiff105112="
              f"{st['share_nothing_diff_105112']}/"
              f"{st['amb_share_nothing_diff_105112']} "
              f"shareNothingDiff113121="
              f"{st['share_nothing_diff_113121']}/"
              f"{st['amb_share_nothing_diff_113121']} "
              f"shareNothingDiff122130="
              f"{st['share_nothing_diff_122130']}/"
              f"{st['amb_share_nothing_diff_122130']} "
              f"shareNothingDiff131139="
              f"{st['share_nothing_diff_131139']}/"
              f"{st['amb_share_nothing_diff_131139']} "
              f"shareNothingDiff140151="
              f"{st['share_nothing_diff_140151']}/"
              f"{st['amb_share_nothing_diff_140151']} "
              f"shareNothingDiff152161="
              f"{st['share_nothing_diff_152161']}/"
              f"{st['amb_share_nothing_diff_152161']} "
              f"shareNothingDiff162169="
              f"{st['share_nothing_diff_162169']}/"
              f"{st['amb_share_nothing_diff_162169']} "
              f"shareNothingDiff170176="
              f"{st['share_nothing_diff_170176']}/"
              f"{st['amb_share_nothing_diff_170176']} "
              f"shareNothingDiff177183="
              f"{st['share_nothing_diff_177183']}/"
              f"{st['amb_share_nothing_diff_177183']})")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"wrote {OUT}: clauses={st['n']} counts={st['counts']} "
          f"kinds={st['kinds']} mention={st['mention']} "
          f"historical={st['hist']} cond={st['cond']} "
          f"actor={st['actor']} th={st['th']} "
          f"candidates={st['cand']} subject={st['subject']} "
          f"subjectMulti={st['subject_multi']} "
          f"condFacet={st['cond_facet']} "
          f"condNums={st['cond_nums']} "
          f"codeless={st['codeless']} specific={st['specific']} "
          f"codelessPairs={st['codeless_pairs']} "
          f"genericTokens={st['generic_tokens']} "
          f"genericPairs={st['generic_only']} "
          f"genericClass={st['generic_class']} "
          f"tokenless={st['tokenless']} "
          f"surfaceTokens={st['surface_tokens']} "
          f"surfacePairs={st['surface_pairs']} "
          f"surfaceClass={st['surface_class']} "
          f"pairClasses={st['pair_classes']} "
          f"amb={st['amb']} ambCounts={st['amb_counts']} "
          f"ambInMarked={st['amb_in_marked']} "
          f"ambInMention={st['amb_in_mention']} "
          f"ambStrong={st['amb_strong']} "
          f"ambWeakGeneric={st['amb_weak_generic']} "
          f"ambWeakSurface={st['amb_weak_surface']} "
          f"ambRare={st['amb_rare']} "
          f"rareTokens={st['rare_tokens']} "
          f"surfaceOverflow={st['surface_overflow']}/"
          f"{st['amb_surface_overflow']} "
          f"overflowSubset={st['overflow_subset']}/"
          f"{st['amb_overflow_subset']} "
          f"overflowAdjudicated={st['overflow_adjudicated']}/"
          f"{st['amb_overflow_adjudicated']} "
          f"overflowResidual={st['overflow_residual']}/"
          f"{st['amb_overflow_residual']} "
          f"gatedObj={st['gated_obj']}/{st['amb_gated_obj']} "
          f"gatedCodedSurface={st['gated_coded']}/"
          f"{st['amb_gated_coded']} "
          f"gatedBandSurface={st['gated_band']}/"
          f"{st['amb_gated_band']} "
          f"gatedBand2Surface={st['gated_band2']}/"
          f"{st['amb_gated_band2']} "
          f"gatedBand3Surface={st['gated_band3']}/"
          f"{st['amb_gated_band3']} "
          f"gatedBand4Surface={st['gated_band4']}/"
          f"{st['amb_gated_band4']} "
          f"gatedBand5Surface={st['gated_band5']}/"
          f"{st['amb_gated_band5']} "
          f"gatedBand6Surface={st['gated_band6']}/"
          f"{st['amb_gated_band6']} "
          f"gatedBand6TokenlessSurface="
          f"{st['gated_band6_tokenless']}/0 "
          f"gatedBand7Surface={st['gated_band7']}/"
          f"{st['amb_gated_band7']} "
          f"gatedBand7MustTokenlessSurface="
          f"{st['gated_band7_must_tokenless']}/0 "
          f"gatedBand7MustCodedOnlySurface="
          f"{st['gated_band7_must_coded_only']}/0 "
          f"gatedBand7MustNotCodedSurface="
          f"{st['gated_band7_mustnot_coded']}/0 "
          f"gatedLowSurface={st['gated_low']}/"
          f"{st['amb_gated_low']} "
          f"gatedLowTokens={st['gated_low_tokens']} "
          f"thEmit={st['th_emit']}/{st['amb_th_emit']} "
          f"ambThSharing={st['amb_th_sharing']} "
          f"markedAmb={st['marked_amb']} "
          f"shareNothingNear={st['share_nothing_near']}/"
          f"{st['amb_share_nothing_near']} "
          f"shareNothingSameLine="
          f"{st['share_nothing_same_line']}/"
          f"{st['amb_share_nothing_same_line']} "
          f"shareNothingDist36="
          f"{st['share_nothing_dist36']}/"
          f"{st['amb_share_nothing_dist36']} "
          f"shareNothingDist720="
          f"{st['share_nothing_dist720']}/"
          f"{st['amb_share_nothing_dist720']} "
          f"shareNothingDist2134="
          f"{st['share_nothing_dist2134']}/"
          f"{st['amb_share_nothing_dist2134']} "
          f"shareNothingDist3560="
          f"{st['share_nothing_dist3560']}/"
          f"{st['amb_share_nothing_dist3560']} "
          f"shareNothingDist61Plus="
          f"{st['share_nothing_dist61plus']}/"
          f"{st['amb_share_nothing_dist61plus']} "
          f"shareNothingDiffNear20="
          f"{st['share_nothing_diff_near20']}/"
          f"{st['amb_share_nothing_diff_near20']} "
          f"shareNothingDiff2134="
          f"{st['share_nothing_diff_2134']}/"
          f"{st['amb_share_nothing_diff_2134']} "
          f"shareNothingDiff3544="
          f"{st['share_nothing_diff_3544']}/"
          f"{st['amb_share_nothing_diff_3544']} "
          f"shareNothingDiff4554="
          f"{st['share_nothing_diff_4554']}/"
          f"{st['amb_share_nothing_diff_4554']} "
          f"shareNothingDiff5563="
          f"{st['share_nothing_diff_5563']}/"
          f"{st['amb_share_nothing_diff_5563']} "
          f"shareNothingDiff6471="
          f"{st['share_nothing_diff_6471']}/"
          f"{st['amb_share_nothing_diff_6471']} "
          f"shareNothingDiff7279="
          f"{st['share_nothing_diff_7279']}/"
          f"{st['amb_share_nothing_diff_7279']} "
          f"shareNothingDiff8086="
          f"{st['share_nothing_diff_8086']}/"
          f"{st['amb_share_nothing_diff_8086']} "
          f"shareNothingDiff8795="
          f"{st['share_nothing_diff_8795']}/"
          f"{st['amb_share_nothing_diff_8795']} "
          f"shareNothingDiff96104="
          f"{st['share_nothing_diff_96104']}/"
          f"{st['amb_share_nothing_diff_96104']} "
          f"shareNothingDiff105112="
          f"{st['share_nothing_diff_105112']}/"
          f"{st['amb_share_nothing_diff_105112']} "
          f"shareNothingDiff113121="
          f"{st['share_nothing_diff_113121']}/"
          f"{st['amb_share_nothing_diff_113121']} "
          f"shareNothingDiff122130="
          f"{st['share_nothing_diff_122130']}/"
          f"{st['amb_share_nothing_diff_122130']} "
          f"shareNothingDiff131139="
          f"{st['share_nothing_diff_131139']}/"
          f"{st['amb_share_nothing_diff_131139']} "
          f"shareNothingDiff140151="
          f"{st['share_nothing_diff_140151']}/"
          f"{st['amb_share_nothing_diff_140151']} "
          f"shareNothingDiff152161="
          f"{st['share_nothing_diff_152161']}/"
          f"{st['amb_share_nothing_diff_152161']} "
          f"shareNothingDiff162169="
          f"{st['share_nothing_diff_162169']}/"
          f"{st['amb_share_nothing_diff_162169']} "
          f"shareNothingDiff170176="
          f"{st['share_nothing_diff_170176']}/"
          f"{st['amb_share_nothing_diff_170176']} "
          f"shareNothingDiff177183="
          f"{st['share_nothing_diff_177183']}/"
          f"{st['amb_share_nothing_diff_177183']} "
          f"overflowTokens={st['overflow_tokens']} "
          f"bandTokens={st['band_tokens']} "
          f"boundary={st['boundary']} "
          f"ambBoundary={st['amb_boundary']} "
          f"spec_sha256={st['sha']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
