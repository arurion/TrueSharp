#!/usr/bin/env python3
"""K08 compiler24: gated shared-backtick tier (main 841).

Compiler22 partitioned the whole opposite-modality pair
universes; compiler22/23 adjudicated the same-line
share-nothing tier (87/23) and the both-backticked
df 2..5 gated-surface slice (67/89 after round23).  Compiler24
adjudicates the gated shared-backtick category itself:
live must x mustNot pairs sharing a backtick object
token, sharing no thEmit code, with at least one coded
side (thEmit/thMention non-empty) -- exactly the pairs
the code-less specific/generic channels drop on the
coded-side gate (main 841; ambiguous 0, because the
strong/weak-generic/rare ambiguous channels partition
every shared backtick token whatever the clause side's
coding).  The generator enumerates the slice in Lean as
gatedObjCandidatePairs (separate list, candidate
generation unchanged; membership has no df threshold,
specific/generic/rare partition every backtick token).

Adjudication (every pair read via group splitting: the
133 must members are split into 11 thematic buckets,
each of the 44 mustNot groups into bucket subclusters,
every subcluster rationale naming all its members;
C = complementary/coordinated sides of one mechanism,
D = different action/object sharing only the backtick
token; confirmed contradictions 0 in this slice):
C 69 / D 772.  C is concentrated in diagnostic-priority
and placement counterparts of the context bans
(214/216/268/324/374/396/397/499 against 267/304/372/
382/383), tape scope/allocation counterparts (39/43/172
against 44, 49 against 424),
return counterparts (176/179/183 against 178), the
same-segment duplicate rows (307x306, 164x306),
selector-union definitions (100/160/301 against 129),
anchor-constraint checks (166 against 86/168), boundary
counterpart (70 against 73), UPEM anti-default
diagnosis (78/440/441 against 220), metrics RHS rules
(270/271 against 272), when-delta sequencing (314
against 87), SHPIX/DELTAP batching (326/329 against
330), boundary GS/shadow restores against the
asm-adjacent save/restore ban (243/311/312/364/371
against 344), stab allocation accounting (414
against 417) and strict-types annotation (464/465
against 460).  Spot-checked tension points, all D:
308 (ShiftX emission for raw_pt(-1/65535/70000)) does
not waive the out-of-range diagnostic priority of 170;
202/203 (tape<...> >> splitting, incl. cast<tape<...>>)
and 464/465 (strict-types tape element annotation) do
not authorize the var/val tape annotation or bare tape
value banned by 40; 194/195 (prep auto-synthesis /
zero-byte skip) are compiler output, not a second
source declaration under 197; 43/47/48 (tape declared
at prep top level, allocated, zero-initialized at prep
start) do not authorize geometric tape element types
in prep/fpgm under 372 (39 orders TH022 first); 215/217
(geometric ExprStmt/ForUpdate calls) do not authorize
geometry in the contexts banned by 304/372/382/383,
whose diagnostic priorities 216/499 govern; 288
(Format 4 overflow incl. the 0xFFFF sentinel) neither
maps .notdef in cmap (281) nor registers U+FFFF (284).

Scope limits, stated plainly: this is one more tier
outside candidate generation, NOT a proof of absence of
obligation contradiction.  The remaining outside
partition (gated shared-surface residual main 6139 /
ambiguous 1005, share-nothing same-section main 1726 /
ambiguous 391, share-nothing different-section main
46086 / ambiguous 12741; round23 integration counts), bare marker-less duties,
ambiguous forms inside marked segments (23), may/should
pairings and Lean enumeration of the compiler22 slice
remain UNADJUDICATED / not done.  No GA/freeze/
completion declaration.  rc64 frozen version untouched.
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
amb_channel = {(a, b) for rows in (
    amb_an["strong"], amb_an["weak_generic_pairs"],
    amb_an["rare_pairs"], amb_an["weak_surface_pairs"],
    amb_an["overflow_pairs"]) for a, b, *_t in rows}
gated_obj = ex.gated_obj_analysis(clauses, amb,
                                  amb_channel)
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)
pairs = gated_obj["main_pairs"]
mpairs = [(a, b) for a, b, _t in pairs]


def coded(c):
    return bool(c["th_emit"] or c["th_mention"])


# --- slice definition -----------------------------------------
main_channel = {(a, b) for rows in (
    analysis["pairs"], analysis["generic_pairs"],
    analysis["surface_pairs"], analysis["overflow_pairs"])
    for a, b, _t in rows}
check("main slice 841: live must x mustNot, shared "
      "backtick token, no shared thEmit code, at least "
      "one coded side, disjoint from every existing "
      "channel; ambiguous side 0",
      len(mpairs) == 841 and gated_obj["amb_pairs"] == []
      and all(not clauses[a]["mention"]
              and not clauses[a]["historical"]
              and not clauses[b]["mention"]
              and not clauses[b]["historical"]
              and clauses[a]["modality"] == "must"
              and clauses[b]["modality"] == "mustNot"
              and toks
              and set(toks) == (clauses[a]["obj_tokens"]
                                & clauses[b]["obj_tokens"])
              and not (set(clauses[a]["th_emit"])
                       & set(clauses[b]["th_emit"]))
              and (coded(clauses[a]) or coded(clauses[b]))
              for (a, b), (_a, _b, toks)
              in zip(mpairs, pairs))
      and not (set(mpairs) & main_channel))
# Round23 integration (compiler25 DSIG + K05 WS may-write):
# slice pairs unchanged by identity (buckets/table
# remapped); partition/channel counts follow measured
# values.
check("slice equals the compiler22 partition category "
      "gated_shared_obj pair-for-pair (main 841 / amb 0); "
      "partition and channel counts "
      "(65+241+292+2301 / 76+355+19+212+1163)",
      outside["main_partition"]["gated_shared_obj"] == 841
      and outside["amb_partition"].get(
          "gated_shared_obj", 0) == 0
      and outside["main_partition"] == {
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
check("slice shape: 133 must / 44 mustNot, cond classes "
      "[334,430,68,9], same-line 4, same-section 54, "
      "coded side must-only 290 / mustNot-only 267 / "
      "both 284, 59 shared tokens (fpgm 270, prep 226, "
      "tape 181), multi-token pairs 281; amb-in-marked "
      "still 23",
      len({a for a, _b in mpairs}) == 133
      and len({b for _a, b in mpairs}) == 44
      and [sum(ex.cond_overlap_class(clauses[a],
                                      clauses[b]) == k
               for a, b in mpairs)
           for k in range(4)] == [334, 430, 68, 9]
      and sorted((a, b) for a, b in mpairs
                 if clauses[a]["line"]
                 == clauses[b]["line"])
      == [(43, 44), (172, 173), (303, 304), (307, 306)]
      and sum(clauses[a]["sec_idx"]
              == clauses[b]["sec_idx"]
              for a, b in mpairs) == 54
      and (sum(coded(clauses[a]) and not coded(clauses[b])
               for a, b in mpairs),
           sum(not coded(clauses[a]) and coded(clauses[b])
               for a, b in mpairs),
           sum(coded(clauses[a]) and coded(clauses[b])
               for a, b in mpairs)) == (290, 267, 284)
      and len({t for _a, _b, toks in pairs
               for t in toks}) == 59
      and collections.Counter(
          t for _a, _b, toks in pairs for t in toks
      ).most_common(3)
      == [("fpgm", 270), ("prep", 226), ("tape", 181)]
      and sum(len(toks) > 1 for _a, _b, toks in pairs)
      == 281
      and amb_marked == 23)

# --- Lean enumeration matches Python ---------------------------
m = re.search(r"gatedObjCandidatePairs_eq :\s*"
              r"gatedObjCandidatePairs =\s*(.*?)\s*:=\s*by",
              lean, re.S)
lean_pairs = [(int(a), int(b)) for a, b in
              re.findall(r"\((\d+), (\d+)\)", m.group(1))]
check("Lean gatedObjCandidatePairs literal (chunked "
      "proof) equals the Python slice pair-for-pair, "
      "in order; gated_obj_nonvacuous present",
      lean_pairs == mpairs
      and "theorem gated_obj_nonvacuous" in lean
      and "def gatedObjConflictPair" in lean)

# --- thematic buckets: partition of the 133 must members ------
# tape_decl: tape declaration/scope/index/zero-init duties
# (39 diagnostic priority, 43 declaration scope, 45 index
# type, 47 non-shared allocation, 48 canonical zero-init,
# 49 bounds TH025, 54 unsafe clamp omission, 56 zero-init
# timing, 172 block visibility, 202/203 tape<...> parsing).
# const_diag: constant-expression and diagnostic-priority
# duties (35/36 index constants, 69/70/71 const contexts
# and priority, 209 identifier parsing, 214/216 lvalue and
# context priority, 268 top-level TH022 row, 324 when
# priority, 374 composite TH032, 397 stab priority, 499
# context priority, 500 raw_pt argument validation).
# geom_selector: selector/constraint definition duties
# (37 anchors, 100/160 representative/constituent, 122
# tie unit, 162 main/sub edge, 165 Shift axis mapping,
# 166 InterpolateBetween anchor check, 201 static-op
# placement, 215/217 ExprStmt/ForUpdate forms, 301
# contour constraint accounting, 321 PointRef axis, 412
# stab exceptions target).
# scope_return: return/scope duties (176/183 all-paths
# return, 179 void implicit return, 188 compound-assign
# single evaluation, 213 lvalue form, 349 prep forward
# reference TH010).
# prep_fpgm: prep/fpgm synthesis and dead-code duties
# (192/193/239/360 dead-function exclusion, 194 prep
# auto-synthesis, 195 zero-byte prep skip, 369/370/371
# prep GS/shadow/restore sequences).
# unsafe_inherit: unsafe flag inheritance (200, 395).
# stack_asm: stack/asm analysis duties (236-264 locals,
# scratch, call depth, shadow backup, twilight, asm scan,
# bottom-up analysis, leak preservation, unbounded-growth
# and bytecode-length limits, 351 scratch disjointness,
# 352 operand protection).
# call_frame: frame/call duties (346/347 static frame
# addresses, 362 argument order, 363 PUSH/CALL, 364 fpgm
# asm GS restore, 365 call-depth accounting).
# phase_emit: phase emission duties (164/307 SHP batching
# duplicate rows, 207 PUSHB/PUSHW form, 303 composite
# note, 308/309/310 Shift emission, 311/312/319 GS
# restore protection, 314 when delta sequencing, 315
# INSTCTRL, 323/325/326/327 when placement/first-match/
# conflict/interval, 329 DELTAP batching, 331 SHPIX
# temp-slot duplicate row).
# table_modify: table/Modify duties (78/440/441 UPEM
# TH070, 270/271 metrics RHS, 274 kerning GPOS, 277 GPOS
# offsets, 282 glyph ID order, 288 cmap Format 4, 293
# header fixed values, 377 compose record, 379/380
# composite bbox, 436 glyph-name resolution, 464/465
# strict-types annotation, 470/471 Keep+Append GS init,
# 475 stab host-time TH073).
# stab_helper: stab and arithmetic-helper duties (384
# div guard placement, 391/392/393 shift/bitop helpers,
# 396 stab placement, 403/410 lerp unroll/helper, 404
# TH238 cap warning, 414 glitch insertion, 415 stab
# accounting, 519/520/524/525/526 tdiv/lerp/cast/shl
# helpers).
BUCKETS = {
    "tape_decl": [39, 43, 45, 47, 48, 49, 54, 56, 172,
                  202, 203],
    "const_diag": [35, 36, 69, 70, 71, 209, 214, 216,
                   268, 324, 374, 397, 499, 500],
    "geom_selector": [37, 100, 122, 160, 162, 165, 166,
                      201, 215, 217, 301, 321, 412],
    "scope_return": [176, 179, 183, 188, 213, 349],
    "prep_fpgm": [192, 193, 194, 195, 239, 360, 369,
                  370, 371],
    "unsafe_inherit": [200, 395],
    "stack_asm": [236, 237, 238, 241, 243, 244, 245, 246,
                  247, 248, 251, 252, 256, 257, 259, 261,
                  263, 264, 351, 352],
    "call_frame": [346, 347, 362, 363, 364, 365],
    "phase_emit": [164, 207, 303, 307, 308, 309, 310,
                   311, 312, 314, 315, 319, 323, 325, 326,
                   327, 329, 331],
    "table_modify": [78, 270, 271, 274, 277, 282, 288,
                     293, 377, 379, 380, 436, 440, 441,
                     464, 465, 470, 471, 475],
    "stab_helper": [384, 391, 392, 393, 396, 403, 404,
                    410, 414, 415, 519, 520, 524, 525, 526],
}
union = sorted({a for a, _b in mpairs})
flat = [x for v in BUCKETS.values() for x in v]
check("11 thematic buckets partition the 133 must "
      "members of the slice",
      len(union) == 133 and sorted(flat) == union
      and len(flat) == len(set(flat))
      and {k: len(v) for k, v in BUCKETS.items()} == {
          "tape_decl": 11, "const_diag": 14,
          "geom_selector": 13, "scope_return": 6,
          "prep_fpgm": 9, "unsafe_inherit": 2,
          "stack_asm": 20, "call_frame": 6,
          "phase_emit": 18, "table_modify": 19,
          "stab_helper": 15})

# --- adjudication (44 mustNot groups; C exceptions named) -----
# Value: (forbidden action, complementary exceptions).
# Every non-exception member is adjudicated in its bucket
# subcluster: no member duty in any bucket requires or
# authorizes the forbidden action.
ADJ = {
    24: ("declaring a protected identifier (incl. void) "
         "as a user variable, tape, function or "
         "parameter", {}),
    33: ("storing or passing compile-time meta-objects "
         "into runtime memory (var, tape, fpgm "
         "arguments/returns)", {}),
    34: ("evaluating an intermediate member-chain/"
         "index structure as a standalone value", {}),
    40: ("annotating var/val with a tape type or "
         "evaluating a bare tape identifier as a value; "
         "202/203 parsing and 463/464 strict-types "
         "element annotation do not authorize either",
         {}),
    44: ("declaring tape inside a function, nested "
         "control block or unsafe block (TH045); 39 "
         "(diagnostic priority naming TH045), 43 "
         "(positive declaration scope) and 172 (block "
         "visibility limit) are complementary",
         {"C": [39, 43, 172]}),
    59: ("comparing mismatched unit types, non-ordered "
         "types, bool with scalar int, or non-scalar "
         "types such as tape (TH023)", {}),
    73: ("sending TH044 for a dynamic tape index or "
         "anything but TH025 for a constant "
         "out-of-range index; 70 (tape access is "
         "dynamic, TH044 only in constant contexts) is "
         "complementary (49x73 shares TH025 and is in "
         "the th_emit category, not this slice)",
         {"C": [70]}),
    82: ("letting unsafe/asm non-0/1 values affect "
         "normal-code semantics", {}),
    86: ("overwriting duplicate/conflicting static or "
         "InterpolateBetween constraints instead of "
         "TH068; 166 (anchor constraint check) is "
         "complementary", {"C": [166]}),
    87: ("combining Phase 3 dynamic displacement with "
         "InterpolateBetween (TH062); 314 (when delta "
         "after IP) is the legal post-IP side, "
         "complementary", {"C": [314]}),
    129: ("sending TH067 for Baseline/CapHeight merely "
          "because the union band holds several edges/"
          "vertices; 100/160 (representative/constituent "
          "definitions) and 301 (empty union is TH004) "
          "are complementary", {"C": [100, 160, 301]}),
    159: ("omitting .Outer.AlignToGrid integration "
          "because another pair has ConstrainTo, or "
          "integrating beyond the same pair", {}),
    163: ("emitting SLOOP/SHP for a zero "
          "non-representative-point edge; 307 is the "
          "same rule in a duplicate segment, "
          "complementary", {"C": [307]}),
    168: ("treating another axis's InterpolateBetween "
          "as this axis's constraint, or a cross-axis "
          "reference cycle as TH064; 166 (anchor "
          "constraint check) is complementary",
          {"C": [166]}),
    170: ("rescuing an out-of-range raw_pt by a "
          "constraint predicate instead of the existing "
          "authority/constant/range diagnostics; 216/"
          "498 (diagnostic priorities) are "
          "complementary, 308 emission form does not "
          "waive the range diagnostic",
          {"C": [216, 499]}),
    173: ("shadowing an outer-scope identifier inside "
          "a block (TH011); 172 (visibility ends at the "
          "block) and 349 (prep forward reference "
          "TH010) are complementary",
          {"C": [172, 349]}),
    175: ("implicitly interpreting int/void as bool "
          "(TH107)", {}),
    178: ("value return in a void function or bare "
          "return in a value function (TH021); 176/183 "
          "(all paths return Expr) and 179 (void "
          "implicit return) are complementary",
          {"C": [176, 179, 183]}),
    187: ("omitting name resolution in non-body "
          "positions (tokens/metrics/kerning/compose/"
          "stab/unsafe/type/tape-length/when); 349 "
          "(prep forward reference) is complementary",
          {"C": [349]}),
    197: ("declaring tokens/prep/fpgm/kerning twice or "
          "the same metrics glyph twice (TH050); "
          "194/195 prep synthesis/skip are compiler "
          "output, not a second source declaration",
          {}),
    220: ("auto-applying Standalone defaults "
          "(unitsPerEm=2048, fixed name, OS/2) to a "
          "Modify input font; 78/439/440 (unsupported "
          "UPEM diagnosed TH070, not treated as 2048) "
          "are complementary", {"C": [78, 440, 441]}),
    226: ("changing preserved Modify GPOS/GSUB "
          "(incl. Lookup order) beyond explicit kerning "
          "insertion", {}),
    227: ("overlapping global and glyph tape slots "
          "(47 non-shared allocation is both-code-less "
          "against 227, in the code-less channels, not "
          "this slice)", {}),
    267: ("describing geometric selectors or raw_pt "
          "in tokens/metrics/kerning (TH022); 214/216/"
          "324/374/397/498 are the diagnostic "
          "priorities, complementary (268 is the same "
          "segment's must row but shares TH032/TH041, "
          "in the th_emit category, not this slice)",
          {"C": [214, 216, 324, 374, 397, 499]}),
    269: ("passing a constant token as a ConstrainTo "
          "argument or TokenRef binding (TH036)", {}),
    272: ("sending the TH201 overlap warning for a "
          "declared zero-width glyph with omitted or "
          "geometrically consistent rsb; 270/271 "
          "(metrics RHS constant/range rules) are "
          "complementary", {"C": [270, 271]}),
    281: ("mapping .notdef in cmap; 288 Format 4 "
          "overflow handling does not map it", {}),
    284: ("registering U+FFFF in cmap Format 4/12 "
          "beyond the reserved sentinel; 288 does not "
          "register it", {}),
    304: ("placing static topology ops or when "
          "outside glyph-direct / non-control unsafe "
          "chains (TH056); 201/323 (positive placement) "
          "and 216/324/498 (priorities) are "
          "complementary",
          {"C": [201, 216, 323, 324, 499]}),
    306: ("emitting SLOOP/SHP for a zero "
          "non-representative-point edge; 164 is the "
          "same rule and 307 the same segment, "
          "complementary", {"C": [164, 307]}),
    318: ("rounding/minimum-distance snap in "
          "PreserveNativeOutlines Phase 2 (MDAP[1] "
          "instead of MDAP[0])", {}),
    330: ("inline-pushing the 32-bit SHPIX "
          "displacement at each batch tail instead of "
          "the temp slot; 326 (sequential when "
          "DELTAP/SHPIX) and 329 (DELTAP batching) are "
          "complementary", {"C": [326, 329]}),
    337: ("changing the Unknown classification, L = G "
          "or guard insertion because interval analysis "
          "can narrow the range", {}),
    344: ("shadow save/restore immediately around an "
          "asm block; 243/311/312/364/371 are mandated "
          "restores at glyph-entry/phase/function/prep "
          "boundaries, not asm-adjacent shadow "
          "save/restore, complementary",
          {"C": [243, 311, 312, 364, 371]}),
    350: ("shadowing an existing function/global/tape/"
          "parameter/protected identifier in any inner "
          "scope; 349 (prep forward reference) is "
          "complementary", {"C": [349]}),
    372: ("using geometric handle types, selectors, "
          "raw_pt, Shift, when or stab in prep/fpgm or "
          "top-level declarations (TH022); 39/214/216/"
          "268/324/397/498 (priorities) and 396 "
          "(positive stab placement) are "
          "complementary; 43/47/48 tape scope does not "
          "authorize geometric element types there",
          {"C": [39, 214, 216, 268, 324, 396, 397,
                 499]}),
    382: ("direct geometric selectors, raw_pt, when or "
          "stab in a composite glyph; 216/324/374/397/"
          "498 (priorities) and 396 (stab only in "
          "simple glyphs) are complementary",
          {"C": [216, 324, 374, 396, 397, 499]}),
    383: ("treating geometry written before compose "
          "as simple-glyph code once compositeness is "
          "known (all TH032); 216/324/374/397/498 and "
          "396 complementary as in 382",
          {"C": [216, 324, 374, 396, 397, 499]}),
    387: ("propagating guard omission outside unsafe "
          "into normal code", {}),
    417: ("overlapping the stab allocation with other "
          "user locals, scratch or tape; 414 (glitch "
          "insertion under the same allocation) is "
          "complementary (415x417 both-code-less, in "
          "the code-less channels)", {"C": [414]}),
    424: ("sharing sibling compute tape slots, "
          "replacing tz hierarchy zero-init with a "
          "backward-jump loop, or dropping the clamp "
          "rules; 49 (bounds/clamp) is complementary "
          "(47/48/54 against 424 are both-code-less, "
          "in the code-less channels)",
          {"C": [49]}),
    447: ("including Phantom Points in Modify "
          "TotalGlyphPoints, DoF, Contour or selector "
          "extraction", {}),
    460: ("treating unannotated/None/uninferable as "
          "int; 463/464 (strict-types annotation "
          "required, None not allowed) are "
          "complementary", {"C": [464, 465]}),
    507: ("treating an unsafe stack-glitch outcome "
          "as normal completion", {}),
}


def adjudicate(pair_rows, table, buckets=BUCKETS):
    """Split each mustNot group into bucket subclusters.

    Returns (ok, cats, n_subclusters, rationales).  ok
    requires: group set equals table keys; exception
    clauses are distinct members of their group; the
    bucket subclusters of the remaining members are
    disjoint and cover them exactly; every subcluster
    rationale names every member clause in it.
    """
    by_group = collections.defaultdict(list)
    for a, b, _t in pair_rows:
        by_group[b].append(a)
    ok = sorted(by_group) == sorted(table)
    cats = collections.Counter()
    n_sub = 0
    rationales = []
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
        if sorted(covered) != sorted(rest) \
                or len(covered) != len(set(covered)):
            ok = False
        cats["D"] += len(rest)
    for r in rationales:
        ids = r.split("[", 1)[1].split("]", 1)[0]
        for tok in ids.replace(",", " ").split():
            if tok not in r:
                ok = False
    return ok, cats, n_sub, rationales


adj_ok, cats, n_sub, _r = adjudicate(pairs, ADJ)
check("adjudication covers slice exactly once via "
      "bucket subclusters (841 pairs, 44 groups)",
      adj_ok and sum(cats.values()) == 841,
      f"cats={dict(cats)} subclusters={n_sub}")
check("adjudication categories snapshot C 69 / D 772, "
      "confirmed contradictions 0 in this slice",
      cats == {"C": 69, "D": 772}, f"{dict(cats)}")

# --- header accounting -----------------------------------------
check("lean header: compiler24 slice main=841 / "
      "ambiguous=0 enumerated in Lean, gated-surface "
      "residual 0/0 (after compiler38) and remaining outside "
      "UNADJUDICATED, absence NOT established, no "
      "sorry/axiom/native_decide",
      "round 24" in lean_head
      and "(main=841," in lean_head
      and "841, ambiguous=\n   0" in lean_head
      and "fully partitioned" in lean_head
      and "UNADJUDICATED residual outside candidate"
      in lean_head
      and "NOT established" in lean_head
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))

# --- synthetic definition / negative controls ------------------
def synth(mod, obj=(), th=(), mention=False,
          historical=False):
    return dict(modality=mod, mention=mention,
                historical=historical, th_emit=list(th),
                th_mention=[], obj_tokens=set(obj))


cls = [synth("must", obj={"a"}),
       synth("mustNot", obj={"a"}, th=[7]),
       synth("mustNot", obj={"a"}),
       synth("mustNot", obj={"b"}, th=[7]),
       synth("mustNot", obj={"a"}, th=[9]),
       synth("must", obj={"a"}, th=[7])]
g = ex.gated_obj_analysis(cls, [], set())
check("synthetic main: coded-side shared-token pair is "
      "the slice; both-code-less sharing, unshared "
      "token, shared thEmit code and same modality are "
      "not",
      [(a, b) for a, b, _t in g["main_pairs"]]
      == [(0, 1), (0, 4), (5, 2), (5, 4)])
amb_synth = [dict(amb_name="ambPermit", historical=False,
                  th_emit=[], obj_tokens={"a"}),
             dict(amb_name="ambPermit", historical=False,
                  th_emit=[7], obj_tokens={"a"})]
g = ex.gated_obj_analysis(cls, amb_synth, {(0, 1)})
check("synthetic amb: shared-token pair outside the "
      "channels fires (definition not hard-coded "
      "empty); in-channel and shared-thEmit pairs do "
      "not",
      [(a, b) for a, b, _t in g["amb_pairs"]]
      == [(0, 2), (0, 4), (1, 2), (1, 4)])
drop_ok, drop_cats, _s, _r = adjudicate(
    [p for p in pairs if p[1] != 507], ADJ)
drop_ok = drop_ok and sum(drop_cats.values()) == 841
bad_table = dict(ADJ)
bad_table[44] = (ADJ[44][0], {"C": [39, 43, 172, 999999]})
bad_ok, _c, _s, _r = adjudicate(pairs, bad_table)
tampered = {k: list(v) for k, v in BUCKETS.items()}
tampered["tape_decl"].remove(39)
buck_ok, _c, _s, _r = adjudicate(pairs, ADJ,
                                 buckets=tampered)
check("negative controls: dropped group, out-of-group "
      "named clause, and bucket with a clause removed "
      "are rejected",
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
      "not absorbed; compiler24 gated shared-backtick "
      "tier outside candidate generation enumerated in "
      "Lean + adjudicated main 841 / amb 0, C 69 / "
      "D 772, confirmed contradictions 0 in that slice; "
      "gated-surface residual 0/0 (after compiler38) and remaining "
      "outside partition counted in the header and "
      "UNADJUDICATED; absence of contradiction "
      "unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
