#!/usr/bin/env python3
"""K08 round 3: mechanical re-extraction of NormativeLaw tables (7.1).

Generates `truesharp-7.1.0-rc1-normative71-draft.lean` from
`spec/truesharp-spec-7.1.0-rc1-draft.md`.  The rc63-based
`NormativeLaw` namespace in the main Lean file (82 sections /
300 cross-references / 204 hand-classified clauses, line numbers
from the rc63 extraction point) is superseded *as an inventory*
by the tables generated here.  It is not deleted: its master audit
theorem still checks the old tables' internal consistency, and
the semantic parts that cannot be extracted mechanically
(deontic subject/condKey classification and conflict checking,
threshold mentions, diagnostic precedence edges, defined-term
DAG) are NOT re-extracted here and remain FAIL / unproven.

Extraction conventions (normative body only):
- Body = lines before the `7.4` changelog heading.  The changelog
  is history, not normative text; it is excluded from every table
  (444 further `X.Y節` occurrences and 11 MUST tokens live there).
- Sections: numbered headings `#{2,5} N(.N)* title` outside fenced
  code blocks.  115 sections (old table: 82; new: 1.1.1, 1.1.2,
  the whole 5.7 Modify Profile subtree).
- Cross-references: dotted `N(.N)+` + optional space + `節`
  occurrences outside fenced code, excluding heading lines.
  `fromIdx` is the enclosing section index (`none` = preamble
  before section 1), `toIdx` the referenced section index.
  Limitations: slash lists (`3.2.2 / 5.2.1 / ... 節`, only the
  last carries `節`), `本節`/`上記` anaphora, and `§` references
  are NOT counted.  This is a stated counting convention, not a
  semantic completeness claim.
- Clause inventory: `MUST NOT` / `MUST` / `MAY` token occurrences
  outside fenced code, with a verbatim excerpt window.  An
  occurrence is not a semantic clause: mentions inside definitions
  or diagnostic prose are included, and Japanese obligation
  phrasing without the English token (なければならない etc.) is
  not.  No subject/condKey classification is attempted.
- Diagnostic precedence: adjacent `THnnn ＞ THmmm` pairs in the
  per-line token stream (codes and `＞` only), outside fenced
  code, excluding heading lines.  Priority stated in words
  (Xに優先してY etc.) without the `＞` notation is NOT counted.
  A rank function (longest path in the extracted graph) is
  emitted so Lean can check every row is rank-decreasing, i.e.
  the extracted graph is acyclic.  That does not prove the
  compiler implements these priorities.

Usage:
  extract_normative71.py           regenerate the .lean file
  extract_normative71.py --check   fail if the .lean file is stale
                                   w.r.t. the current spec
"""
import hashlib
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
OUT = os.path.join(os.path.dirname(__file__),
                   "truesharp-7.1.0-rc1-normative71-draft.lean")
CHUNK = 50

HEADING = re.compile(
    r"^(?:(#{2,5}) (\d+(?:\.\d+)*)\.?\s+(.*)"
    r"|<h[2-5]>(\d+(?:\.\d+)*)\.?\s+(.*?)</h[2-5]>.*)$")
# compiler127: also recognise an HTML heading on a single
# line (spec 3.9 sits on a former blank line so that the
# line numbers -- and with them the K08 line-distance
# adjudication tiers -- of every existing clause stay put).
# Groups 2/3 (markdown) and 4/5 (HTML) are unified below
# by _heading_parts().

def _heading_parts(m):
    """(section, title) from a HEADING match (md or HTML)."""
    return (m.group(2) or m.group(4),
            m.group(3) or m.group(5) or "")
CROSSREF = re.compile(r"(?<![\d.])(\d+(?:\.\d+)+)\s*節")
MUSTTOK = re.compile(r"MUST NOT|MUST|MAY(?![A-Z])")


def extract(spec_text):
    lines = spec_text.splitlines()
    # locate changelog start (first 7.4 heading)
    changelog_line = None
    in_fence = False
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m and _heading_parts(m)[0] == "7.4":
            changelog_line = i
            break
    if changelog_line is None:
        raise SystemExit("7.4 changelog heading not found")
    body = lines[:changelog_line - 1]

    sections = []          # (sec_str, line, title)
    sec_index = {}
    crossrefs = []         # (from_idx or None, to_idx, line)
    clauses = []           # (sec_idx or None, line, modality, excerpt)
    precedence = []        # (sec_idx or None, line, higher, lower)
    cur_idx = None
    in_fence = False
    for i, line in enumerate(body, 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            sec = _heading_parts(m)[0]
            if sec in sec_index:
                raise SystemExit(f"duplicate section {sec}")
            sec_index[sec] = len(sections)
            sections.append((sec, i, _heading_parts(m)[1].strip()))
            cur_idx = sec_index[sec]
            continue  # heading lines carry no crossref/clause rows
        for rm in CROSSREF.finditer(line):
            to = rm.group(1)
            if to not in sec_index and to not in _all_sections(body):
                raise SystemExit(f"dangling crossref {to} at line {i}")
            crossrefs.append((cur_idx, to, i))
        for mm in MUSTTOK.finditer(line):
            modality = {"MUST": "must", "MUST NOT": "mustNot",
                        "MAY": "may"}[mm.group(0)]
            lo = max(0, mm.start() - 30)
            hi = min(len(line), mm.end() + 30)
            clauses.append((cur_idx, i, modality, line[lo:hi]))
        toks = re.findall(r"TH\d{3}|＞", line)
        for a, b, c in zip(toks, toks[1:], toks[2:]):
            if b == "＞":
                precedence.append((cur_idx, i, int(a[2:]), int(c[2:])))
    # resolve crossref targets (forward references allowed)
    resolved = []
    for from_idx, to, i in crossrefs:
        if to not in sec_index:
            raise SystemExit(f"dangling crossref {to} at line {i}")
        resolved.append((from_idx, sec_index[to], i))
    return changelog_line, sections, resolved, clauses, precedence


_ALL_CACHE = None


def _all_sections(body):
    global _ALL_CACHE
    if _ALL_CACHE is None:
        _ALL_CACHE = set()
        in_fence = False
        for line in body:
            if line.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = HEADING.match(line)
            if m:
                _ALL_CACHE.add(_heading_parts(m)[0])
    return _ALL_CACHE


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


def opt_nat(v):
    return "none" if v is None else f"(some {v})"


def chunks(rows):
    return [rows[i:i + CHUNK] for i in range(0, len(rows), CHUNK)]


def emit_table(name, ty, rows):
    """rows: list of Lean row strings. Returns Lean source."""
    parts = []
    cs = chunks(rows)
    for ci, c in enumerate(cs):
        parts.append(f"private def {name}Chunk{ci} : List {ty} := [")
        for r in c:
            parts.append(f"  {r},")
        parts.append("]")
        parts.append("")
    joined = " ++ ".join(f"{name}Chunk{ci}" for ci in range(len(cs)))
    parts.append(f"def {name} : List {ty} :=")
    parts.append(f"  {joined}")
    parts.append("")
    return "\n".join(parts), len(cs)


def chunked_all_proof(name, nchunks, pred):
    """Proof that (name.all pred) = true, decided per chunk."""
    lines = [f"  simp only [{name}, listAllAppend]"]
    for ci in range(nchunks):
        lines.append(
            f"  have h{ci} : {name}Chunk{ci}.all {pred} = true "
            f":= by decide")
    hs = ", ".join(f"h{ci}" for ci in range(nchunks))
    lines.append(f"  simp only [{hs}, Bool.and_self]")
    return "\n".join(lines)


def generate(spec_text):
    sha = hashlib.sha256(spec_text.encode("utf-8")).hexdigest()
    changelog_line, sections, crossrefs, clauses, precedence = \
        extract(spec_text)
    nsec, nref, ncl = len(sections), len(crossrefs), len(clauses)
    nprec = len(precedence)
    counts = {m: sum(1 for c in clauses if c[2] == m)
              for m in ("must", "mustNot", "may")}

    # rank = longest path following higher->lower edges; the
    # generator fails loudly if the extracted graph has a cycle
    graph = {}
    for _, _, hi, lo in precedence:
        graph.setdefault(hi, set()).add(lo)
        graph.setdefault(lo, set())
    rank = {}

    def rank_of(u, stack):
        if u in rank:
            return rank[u]
        if u in stack:
            raise SystemExit(f"precedence cycle through TH{u:03d}")
        r = 0
        for v in graph.get(u, ()):
            r = max(r, rank_of(v, stack | {u}) + 1)
        rank[u] = r
        return r

    for u in list(graph):
        rank_of(u, set())

    sec_rows = [f"⟨{idx}, {lean_str(sec)}, {line}, {lean_str(title)}⟩"
                for idx, (sec, line, title) in enumerate(sections)]
    ref_rows = [f"⟨{opt_nat(f)}, {t}, {line}⟩"
                for f, t, line in crossrefs]
    cl_rows = [f"⟨{idx}, {opt_nat(s)}, {line}, .{mod}, "
               f"{lean_str(excerpt)}⟩"
               for idx, (s, line, mod, excerpt) in enumerate(clauses)]

    sec_src, nsec_chunks = emit_table("sections71", "Sec71", sec_rows)
    ref_src, nref_chunks = emit_table("crossRefs71", "Ref71", ref_rows)
    cl_src, ncl_chunks = emit_table("clauses71", "Clause71", cl_rows)
    prec_rows = [f"⟨{opt_nat(s)}, {line}, {hi}, {lo}⟩"
                 for s, line, hi, lo in precedence]
    prec_src, nprec_chunks = emit_table("precedence71", "Prec71",
                                        prec_rows)
    rank_cases = "\n".join(
        f"  | {code} => {rank[code]}" for code in sorted(rank))

    header = f"""/- TrueSharp 7.1.0-rc1 NormativeLaw re-extraction (K08 round 3, draft,
   unfrozen).  GENERATED by ga-lean/extract_normative71.py from
   spec/truesharp-spec-7.1.0-rc1-draft.md
   (SHA-256 {sha}).
   Do not hand-edit; regenerate instead.  `--check` fails if stale.

   Scope: mechanical inventory of the normative body (lines before
   the 7.4 changelog heading at line {changelog_line}; changelog excluded).
   {nsec} numbered sections, {nref} dotted `X.Y` cross-reference
   occurrences, {ncl} MUST/MUST NOT/MAY token occurrences
   (must={counts['must']}, mustNot={counts['mustNot']}, may={counts['may']}),
   and {nprec} adjacent diagnostic-precedence pair occurrences.
   This supersedes the rc63-based `NormativeLaw` tables in the main
   Lean file as an inventory (82 sections / 300 cross-references /
   204 clauses with rc63 line numbers; none of its 82 section line
   numbers still matches the 7.1 text).

   NOT established here (FAIL / unproven, unchanged): semantic
   deontic clause segmentation, subject/condKey classification and
   contradiction checking, threshold-mention consistency,
   defined-term DAG, representative-point
   formalization, and any compiler/extraction/VM proof.
   Cross-reference counting misses slash lists, `本節` anaphora and
   `§` references; MUST occurrences include mere mentions and miss
   Japanese-only obligation phrasing.  No GA/freeze/completion
   claim is made. -/
namespace TrueSharp
namespace NormativeLaw71

private theorem listAllAppend {{α : Type _}} (p : α → Bool)
    (xs ys : List α) :
    (xs ++ ys).all p = (xs.all p && ys.all p) := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp [List.all_cons, ih, Bool.and_assoc]

/-- One numbered heading of the normative body.  `idx` is the
    position in `sections71` and is how cross-references and
    clause rows name their section. -/
structure Sec71 where
  idx : Nat
  sec : String
  line : Nat
  title : String
  deriving DecidableEq, Repr

/-- One dotted cross-reference occurrence.  `fromIdx = none` is
    the preamble before section 1. -/
structure Ref71 where
  fromIdx : Option Nat
  toIdx : Nat
  line : Nat
  deriving DecidableEq, Repr

inductive Modality71 where
  | must
  | mustNot
  | may
  deriving DecidableEq, Repr

/-- One MUST/MUST NOT/MAY token occurrence with a verbatim
    excerpt window (substring of the cited spec line).  An
    occurrence is not a semantic clause. -/
structure Clause71 where
  idx : Nat
  secIdx : Option Nat
  line : Nat
  modality : Modality71
  excerpt : String
  deriving DecidableEq, Repr

/-- One adjacent `THnnn ＞ THmmm` precedence occurrence; codes are
    the numeric part (51 means TH051).  `higher` is diagnosed
    before `lower`. -/
structure Prec71 where
  secIdx : Option Nat
  line : Nat
  higher : Nat
  lower : Nat
  deriving DecidableEq, Repr

"""
    body = header + sec_src + "\n" + ref_src + "\n" + cl_src + "\n" + prec_src + f"""
theorem sections71_length : sections71.length = {nsec} := by
  simp only [sections71, List.length_append]; rfl

theorem sections71_idx_is_range :
    sections71.map Sec71.idx = List.range {nsec} := by
  simp only [sections71, List.map_append]
  rfl

def strictlyIncreasing : List Nat → Bool
  | [] => true
  | [_] => true
  | a :: b :: rest => (a < b) && strictlyIncreasing (b :: rest)

theorem sections71_lines_increasing :
    strictlyIncreasing (sections71.map Sec71.line) = true := by
  decide

theorem crossRefs71_length : crossRefs71.length = {nref} := by
  simp only [crossRefs71, List.length_append]; rfl

/-- Every cross-reference target resolves to a section of the
    normative body, and every occurrence is inside the body. -/
theorem crossRefs71_targets_resolve :
    crossRefs71.all (fun r =>
      r.toIdx < {nsec} && r.line < {changelog_line} &&
      (match r.fromIdx with | none => true | some f => f < {nsec}))
      = true := by
{chunked_all_proof("crossRefs71", nref_chunks,
                   "(fun r => r.toIdx < " + str(nsec) +
                   " && r.line < " + str(changelog_line) +
                   " && (match r.fromIdx with"
                   " | none => true | some f => f < " + str(nsec) + "))")}

theorem clauses71_length : clauses71.length = {ncl} := by
  simp only [clauses71, List.length_append]; rfl

set_option maxRecDepth 8192 in
theorem clauses71_modality_counts :
    (clauses71.filter (fun c => c.modality == .must)).length
      = {counts['must']} ∧
    (clauses71.filter (fun c => c.modality == .mustNot)).length
      = {counts['mustNot']} ∧
    (clauses71.filter (fun c => c.modality == .may)).length
      = {counts['may']} := by
  decide

theorem clauses71_within_body :
    clauses71.all (fun c =>
      c.line < {changelog_line} &&
      (match c.secIdx with | none => true | some s => s < {nsec}))
      = true := by
{chunked_all_proof("clauses71", ncl_chunks,
                   "(fun c => c.line < " + str(changelog_line) +
                   " && (match c.secIdx with"
                   " | none => true | some s => s < " + str(nsec) + "))")}

theorem precedence71_length : precedence71.length = {nprec} := by
  simp only [precedence71, List.length_append]; rfl

/-- Longest-path rank in the extracted precedence graph
    (0 for codes that never appear as `lower`-only leaves and
    for unlisted codes). -/
def precRank71 : Nat → Nat
{rank_cases}
  | _ => 0

/-- Every extracted precedence row is rank-decreasing, so the
    extracted graph is acyclic.  Priority stated in words without
    the `＞` notation is not in the table, and compiler behaviour
    is not proved. -/
theorem precedence71_acyclic :
    precedence71.all (fun e => precRank71 e.lower < precRank71 e.higher)
      = true := by
  decide

end NormativeLaw71
end TrueSharp
"""
    return body, (nsec, nref, ncl, counts, changelog_line, sha, nprec)


def main():
    spec_text = open(SPEC, encoding="utf-8").read()
    src, stats = generate(spec_text)
    nsec, nref, ncl, counts, changelog_line, sha, nprec = stats
    if "--check" in sys.argv:
        cur = open(OUT, encoding="utf-8").read() \
            if os.path.exists(OUT) else ""
        if cur != src:
            print("FAIL normative71 .lean is stale w.r.t. spec "
                  f"(spec sha256={sha}); regenerate with "
                  "extract_normative71.py")
            return 1
        print(f"PASS normative71 .lean matches spec "
              f"(sections={nsec} crossrefs={nref} clauses={ncl} "
              f"precedence={nprec} "
              f"counts={counts} changelog_line={changelog_line})")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"wrote {OUT}: sections={nsec} crossrefs={nref} "
          f"clauses={ncl} precedence={nprec} counts={counts} "
          f"changelog_line={changelog_line} spec_sha256={sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
