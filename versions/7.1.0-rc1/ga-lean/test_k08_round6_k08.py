#!/usr/bin/env python3
"""K08 round 6: subject/condition classification + code-less
obligation contradiction candidates.

Checks the round-6 extension of extract_semantic71.py:
surface-lexicon subjectMask/primarySubject, condition-span
condMask/condNums, and code-less must/mustNot candidate pairs
sharing a specific object token (df 2..5).  Every candidate
pair must be covered by the human adjudication table below
(keyed by the mustNot clause index); a new pair FAILS this
test until adjudicated, it is never silently absorbed.
Pairs sharing only a generic token (df > 5) were an
unadjudicated residual in round 6, counted and pinned as a
snapshot; round 7 enumerates and adjudicates them
(test_k08_round7_k08.py).
This is candidate generation + adjudication, NOT a proof of
absence of contradiction.  No GA/freeze/completion claim.
Spec is edited by another workstream in parallel: after any
spec edit, regenerate both tables, re-adjudicate new
candidates, sync into the main Lean file, and update the
snapshots below with the reason.
"""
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
lean = open(LEAN, encoding="utf-8").read()
main = open(MAIN, encoding="utf-8").read()

# --- classification snapshots (current spec; see docstring) ---
# Round 6 first run on spec c3a2a486...; parallel spec edit
# (7d157fcd...) changed only the generic-only residual
# 231 -> 225, candidate pairs unchanged.
n_subj = sum(1 for c in clauses if c["subject_mask"])
n_multi = sum(1 for c in clauses
              if bin(c["subject_mask"]).count("1") > 1)
n_cond_facet = sum(1 for c in clauses if c["cond_mask"])
n_cond_nums = sum(1 for c in clauses if c["cond_nums"])
check("subject classified 415/492 (multi-hit 300, unclassified 77)",
      (n_subj, n_multi) == (415, 300),
      f"classified={n_subj} multi={n_multi}")
check("condition-facet classified 89, cond-span numerals 80",
      (n_cond_facet, n_cond_nums) == (89, 80),
      f"facet={n_cond_facet} nums={n_cond_nums}")
check("conditional but facet-unknown 68/157 (lexicon limit)",
      sum(1 for c in clauses
          if c["has_cond"] and not c["cond_mask"]) == 68)
check("code-less eligible 349 (must 224 / mustNot 125)",
      len(analysis["eligible"]) == 349
      and analysis["n_must"] == 224
      and analysis["n_mustnot"] == 125)
check("specific tokens 112, generic-only pairs 225 "
      "(round 7: enumerated + adjudicated, not absorbed)",
      len(analysis["specific"]) == 112
      and analysis["generic_only"] == 225,
      f"specific={len(analysis['specific'])} "
      f"generic={analysis['generic_only']}")

# --- Lean rows carry the new fields verbatim -------------------
STR = r'"((?:[^"\\]|\\.)*)"'
row_re = re.compile(
    r"⟨(\d+), (?:none|\(some \d+\)), \d+, \.\w+, \d+, "
    r"(?:true|false), (?:true|false), (?:true|false), \d+, "
    r"\[[0-9, ]*\], \[[0-9, ]*\], " + STR +
    r", (\d+), (\d+), (\d+), \[([0-9, ]*)\], \[([0-9, ]*)\], "
    r"\[[0-9, ]*\], \d+, \d+⟩")


def nums(s):
    return [int(x) for x in s.split(",") if x.strip()]


lean_new = [(int(m.group(3)), int(m.group(4)), int(m.group(5)),
             nums(m.group(6)), nums(m.group(7)))
            for m in row_re.finditer(lean.split("\ndef clausesS :")[0])]
want_new = [(c["subject_mask"], c["primary_subject"],
             c["cond_mask"], c["cond_nums"],
             c["specific_obj_token_ids"]) for c in clauses]
check("lean rows == subject/cond/token fields (ordered)",
      lean_new == want_new,
      f"lean={len(lean_new)} clauses={len(want_new)}")
check("specificTokenNames dictionary in lean",
      all(f'"{t}"' in lean.split("def specificTokenNames")[1]
          .split("\n\n")[0] for t in analysis["specific"]))
check("subject/cond lexicon names in lean",
      "subjectNames" in lean and "condFacetNames" in lean
      and all(f'"{n}"' in lean for n, _p in ex.SUBJECTS)
      and all(f'"{n}"' in lean for n, _p in ex.COND_FACETS))
check("no sorry/axiom/native_decide in semantic lean",
      not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                    lean, re.M))

# --- candidate pairs + adjudication coverage -------------------
pairs = [(a, b) for a, b, _t in analysis["pairs"]]
EXPECTED_PAIRS = [
    (5, 6), (8, 9), (34, 33), (34, 362), (34, 425), (35, 159),
    (35, 362), (37, 299), (43, 39), (55, 299), (91, 362),
    (113, 117), (113, 149), (113, 299), (150, 149), (150, 362),
    (152, 149), (152, 299), (154, 153), (155, 33), (155, 149),
    (155, 362), (163, 39), (165, 39), (169, 39), (180, 265),
    (185, 149), (191, 153), (193, 33), (193, 159), (193, 362),
    (193, 425), (199, 149), (242, 153), (255, 172), (255, 210),
    (261, 265), (263, 265), (268, 265), (270, 265), (273, 265),
    (274, 172), (290, 153), (291, 153), (296, 153), (298, 117),
    (298, 149), (298, 299), (300, 299), (312, 311), (322, 299),
    (349, 153), (349, 299), (357, 172), (357, 362), (378, 396),
    (397, 204), (397, 422), (397, 423), (414, 172), (414, 210),
    (414, 265), (414, 362), (415, 422), (415, 423),
]
# Human adjudication (round 6, reports/round6-k08.md), keyed
# by mustNot clause: every candidate is same-segment
# complementary, condition/profile-scope disjoint, or a
# different action sharing only an object token.  None is a
# confirmed contradiction; absence is not proven.
ADJUDICATED = {
    6: "same segment: UPEM=2048 duty vs no silent conversion",
    9: "same segment: onCurve required vs omission is not true",
    33: "intermediate selector structure is not a standalone "
        "value; duties are index form / parse uniqueness / "
        "axis inference, different action",
    39: "tape is not a first-class value; duties are arr index "
        "type and return termination (return arr is the "
        "prohibited case, complementary)",
    117: "alias declaration alone is not pair-wide tie "
         "judgement; duties are use-part judgement and "
         "PreserveNativeOutlines flag bits, complementary",
    149: "do not omit .Outer.AlignToGrid integration because "
         "of another pair; duties are definitions, use-part "
         "judgement, placement and flag bits, different action",
    153: "b=0: do not emit SLOOP/SHP; same-segment duty is "
         "b>=1 batch splitting (condition-disjoint), other "
         "duties are PUSHB encoding / asm accounting / Shift "
         "batching / prep INSTCTRL, different action",
    159: "do not rescue out-of-range raw_pt by constraint "
         "predicate; duties are constant-int argument and "
         "parse uniqueness, complementary",
    172: "do not omit name resolution in non-body positions; "
         "duties are kerning/metrics/compose handling and "
         "Modify name resolution, complementary",
    204: "Standalone fixed values must not auto-apply to "
         "Modify; duty maintains section 5.2 as Standalone "
         "only, profile-scope complementary",
    210: "preserved Modify GPOS/GSUB must not change except "
         "explicit kerning insertion; duties are Standalone "
         "kerning generation and Modify name resolution",
    265: "do not store U+FFFF -> GID>=1 in cmap; duties are "
         "prep skipping, .notdef synthesis, GlyphID order, "
         "sentinel segment (GID 0, complementary), cmap fixed "
         "values, post format, Modify name resolution",
    299: "minimum_distance bit must not remain (stem "
         "expansion); same-segment duty sets flag bits to "
         "zero, other duties mention MDAP/StemPair/Width/"
         "RestoreDefaultGS for different actions",
    311: "do not inline-push displacement in promoted SHPIX "
         "batches; same-segment duty pre-stores it and "
         "batch-splits, complementary",
    362: "direct geometry/when/stab prohibited inside "
         "composite glyphs; duties are simple-glyph selector "
         "definitions, parse, compose compilation and name "
         "resolution, scope-disjoint",
    396: "stab allocation must not overlap locals/tape; duty "
         "is inject_bytecode_glitch constant-bool validation, "
         "different action",
    422: "do not overwrite head.unitsPerEm/metadata with "
         "Standalone fixed values; duties maintain Standalone "
         "section 5.2 and preserve Modify UPEM, complementary",
    423: "duplicate marker row of 422 (fullwidth-parenthesis "
         "bilingual merge limit); same adjudication as 422",
    425: "Phantom Points excluded from Modify Contour/"
         "selector extraction; duties are Contour index form "
         "and parse uniqueness, scope-disjoint",
}
check("candidate pairs == adjudicated pair snapshot (65)",
      pairs == EXPECTED_PAIRS, f"pairs={len(pairs)}")
check("every candidate mustNot adjudicated, no extras",
      sorted({b for _a, b in pairs}) == sorted(ADJUDICATED),
      f"mustNots={sorted({b for _a, b in pairs})}")
lean_pairs = [(int(a), int(b)) for a, b in re.findall(
    r"\((\d+), (\d+)\)",
    lean.split("codelessCandidatePairs_eq")[1].split("]")[0])]
check("lean codelessCandidatePairs theorem lists same pairs",
      lean_pairs == pairs, f"lean={len(lean_pairs)}")
classes = [0, 0, 0, 0]
for a, b in pairs:
    classes[ex.cond_overlap_class(clauses[a], clauses[b])] += 1
check("condition-overlap classes [35, 21, 8, 1]",
      classes == [35, 21, 8, 1], str(classes))
check("subject-mask overlap 49/65, same-line 6/65",
      sum(1 for a, b in pairs
          if clauses[a]["subject_mask"]
          & clauses[b]["subject_mask"]) == 49
      and sum(1 for a, b in pairs
              if clauses[a]["line"] == clauses[b]["line"]) == 6)

# --- synthetic injection non-vacuity (python mirror) -----------
base = dict(modality="must", mention=False, historical=False,
            th_emit=[], th_mention=[], has_cond=False,
            cond_mask=0, obj_tokens={"Widget"})
prohib = dict(base, modality="mustNot", has_cond=True,
              cond_mask=1)
check("synthetic code-less pair eligible + class 1; "
      "coded clause ineligible",
      ex.codeless_eligible(base) and ex.codeless_eligible(prohib)
      and ex.cond_overlap_class(base, prohib) == 1
      and not ex.codeless_eligible(dict(base, th_mention=[1])))

# --- main header disclosure + generator/sync checks ------------
# Header window widened in round 7: the round-7 disclosure
# paragraph pushed the not-a-proof sentence past 6000 chars.
head = main[:8000]
check("main header: round6 code-less candidates + residual + "
      "not a proof",
      "code-less" in head and "UNADJUDICATED" in head
      and "NOT a proof of absence of contradiction" in head)
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run([sys.executable, os.path.join(HERE, script),
                        "--check"], capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; generic-only residual unadjudicated; no "
      "GA/freeze declaration)")
sys.exit(1 if fails else 0)
