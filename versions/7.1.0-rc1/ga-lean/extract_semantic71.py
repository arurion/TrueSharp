#!/usr/bin/env python3
"""K08 round 4: semantic clause segmentation + deontic candidate check.

Extends the round-3 occurrence inventory (extract_normative71.py:
405 MUST/MUST NOT/MAY token occurrences) with a *semantic layer*:

- Segmentation: normative-body lines (before the 7.4 changelog
  heading, fenced code excluded) are split into sentence segments
  on `。` and table-cell `|`.  One clause row is emitted per
  deontic marker in a segment.
- Marker lexicon (explicit, stated convention): English
  MUST / MUST NOT / MAY / SHOULD / SHOULD NOT and Japanese
  なければならない・なければならず (duty), してはならない・
  してはならず・禁止される/する/だ (prohibition), してよい・
  してもよい (permission), 必須である/とし/とする/だ (duty).
  A Japanese marker immediately followed by a parenthetical
  English marker of the same modality is ONE bilingual clause,
  not two.  Ambiguous forms (できる, 許容される, 認める,
  禁止され without る, plain する/とする duties without a
  marker) are NOT counted; coverage is therefore a stated
  lower bound, not semantic completeness.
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

This file does not prove absence of contradictions, does not
classify clause subjects beyond section/actor surface forms,
and makes no GA/freeze/completion claim.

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
    ("mustNot", re.compile(r"してはならない|してはならず")),
    ("must", re.compile(r"なければならない|なければならず")),
    ("may", re.compile(r"してよい|してもよい")),
    ("mustNot", re.compile(r"禁止(?:される|する|だ|である)")),
    ("must", re.compile(r"必須(?:である|とし|とする|だ)")),
]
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
            if not merged:
                continue
            emit, mention_th = th_roles(seg)
            actor = 0
            for code, pat in ACTORS:
                if pat.search(seg):
                    actor = code
                    break
            seg_stripped = seg.strip()
            for mod, kind in merged:
                clauses.append(dict(
                    sec_idx=cur_idx, line=i, modality=mod, kind=kind,
                    mention=(cur_sec == "1.2"),
                    historical=("rc64 では" in seg
                                and "だった" in seg),
                    has_cond=bool(COND.search(seg)),
                    actor=actor, th_emit=emit, th_mention=mention_th,
                    excerpt=seg_stripped[:EXCERPT_CAP]))
    if changelog_line is None:
        raise SystemExit("7.4 changelog heading not found")
    return changelog_line, sections, clauses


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
            f"{lean_str(c['excerpt'])}⟩")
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

    src = f"""/- TrueSharp 7.1.0-rc1 semantic clause layer (K08 round 4, draft,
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
    spec line (capped). -/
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
  deriving DecidableEq, Repr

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
  ⟨0, none, 0, .must, 0, false, false, false, 0, [999], [], ""⟩

private def synthProhib : SClause :=
  ⟨1, none, 0, .mustNot, 0, false, false, false, 0, [999], [], ""⟩

/-- Non-vacuity: unlike the rc63 (subject, condKey) check
    (0 duplicate groups, never fired), this predicate fires
    on a planted must/mustNot pair over the same code, and
    does not fire on a same-modality pair. -/
theorem conflictPair_nonvacuous :
    conflictPair synthDuty synthProhib = true ∧
    conflictPair synthDuty synthDuty = false := by
  decide

end NormativeSemantic71
end TrueSharp
"""
    stats = dict(n=len(clauses), counts=counts, kinds=kinds,
                 cand=cand, mention=n_mention, hist=n_hist,
                 cond=n_cond, actor=n_actor, th=n_th,
                 sections=len(sections), sha=sha,
                 changelog=changelog_line)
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
              f"kinds={st['kinds']} candidates={st['cand']})")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"wrote {OUT}: clauses={st['n']} counts={st['counts']} "
          f"kinds={st['kinds']} mention={st['mention']} "
          f"historical={st['hist']} cond={st['cond']} "
          f"actor={st['actor']} th={st['th']} "
          f"candidates={st['cand']} spec_sha256={st['sha']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
