#!/usr/bin/env python3
"""Compiler round 8B: mechanical split-compile cohabitation checks.

Round 7 (reports/compiler9-lean.md) compiled the main Lean file in
three pieces under Lean 4.22.0 because the whole 13,134-line file
OOM-killed in this VM: the pre-generated body (lines 1-10,243) and
the two generated tables standalone.  Split compilation alone does
not check what happens when the pieces share one environment:

- exact fully-qualified name collisions across the split boundary
  (a duplicate declaration is an error in one file, invisible when
  the pieces are compiled apart);
- structure-field / inductive-constructor subnames colliding with
  declarations in another piece;
- forward interaction: the generated tables sit *after* the body
  inside `namespace TrueSharp`, so an unqualified identifier in a
  generated table that standalone resolved to a core/root name could
  in the combined file be shadowed by a `TrueSharp.<name>`
  declaration from the body (and the semantic table could likewise
  be shadowed by `TrueSharp.NormativeLaw71.<name>` from the
  normative table, which it never sees standalone);
- explicit qualified references across the boundary;
- global-effect commands (instance / notation / macro / syntax /
  elab / open / export / variable / attribute / initialize) whose
  effect would differ between split and combined compilation;
- namespace/section balance at the boundary and byte equality of
  the embedded GENERATED regions with the standalone tables.

This script checks all of the above mechanically over the current
files.  It is a lexical analysis, not a Lean elaboration: it does
not prove the combined file elaborates (see reports/
compiler10-lean.md for the skeleton cohabitation compile and the
remaining FAILs).  No GA/freeze/completion claim is made.

Usage:
  check_lean_split.py [--json] [--skeleton-out PATH]

--skeleton-out writes a skeleton file holding every declaration of
the main file (body + both generated tables, in order, with the
same namespace open/close sequence) as `def <name> : Unit := ()`,
plus structure-field / constructor subnames.  Compiling that
skeleton in one Lean process tests that all names can coexist in a
single environment; it does not test types, proofs, or instance
resolution of the real declarations.
"""
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")
TABLES = [
    ("normative71",
     os.path.join(HERE, "truesharp-7.1.0-rc1-normative71-draft.lean")),
    ("semantic71",
     os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")),
]

DECL_RE = re.compile(
    r"^(?P<mods>(?:private\s+|protected\s+|noncomputable\s+|"
    r"partial\s+|unsafe\s+)*)"
    r"(?P<kind>def|theorem|lemma|structure|class|inductive|abbrev|"
    r"instance|axiom|opaque)\b\s*(?P<name>[^\s:({\[∀]+)?")
NS_RE = re.compile(r"^namespace\s+([^\s]+)\s*$")
SECTION_RE = re.compile(r"^section(?:\s+([^\s]+))?\s*$")
END_RE = re.compile(r"^end(?:\s+([^\s]+))?\s*$")
GLOBAL_RE = re.compile(
    r"^(scoped\s+|local\s+)?(instance|notation|infixl|infixr|infix|"
    r"prefix|postfix|macro|syntax|elab|attribute|open|export|"
    r"variable|universe|initialize|builtin_initialize|"
    r"declare_syntax_cat|set_option)\b")
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_']*")
QUAL_RE = re.compile(r"TrueSharp(?:\.[A-Za-z_][A-Za-z0-9_']*)+")


def begin(name):
    return f"/- ===== BEGIN GENERATED: {name} (do not hand-edit) ===== -/"


def end(name):
    return f"/- ===== END GENERATED: {name} ===== -/"


def strip_comments_strings(text):
    """Blank out comments and string literals, preserving lines."""
    out = []
    i, n = 0, len(text)
    depth = 0          # block-comment nesting
    in_line = False
    in_str = False
    while i < n:
        c = text[i]
        two = text[i:i + 2]
        if in_line:
            if c == "\n":
                in_line = False
                out.append(c)
            else:
                out.append(" ")
            i += 1
        elif depth:
            if two == "/-":
                depth += 1
                out.append("  ")
                i += 2
            elif two == "-/":
                depth -= 1
                out.append("  ")
                i += 2
            else:
                out.append("\n" if c == "\n" else " ")
                i += 1
        elif in_str:
            if c == "\\":
                out.append("  ")
                i += 2
            elif c == '"':
                in_str = False
                out.append(" ")
                i += 1
            else:
                out.append("\n" if c == "\n" else " ")
                i += 1
        elif two == "--":
            in_line = True
            out.append("  ")
            i += 2
        elif two == "/-":
            depth = 1
            out.append("  ")
            i += 2
        elif c == '"':
            in_str = True
            out.append(" ")
            i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


class Decl:
    def __init__(self, kind, name, fq, private, line):
        self.kind, self.name, self.fq = kind, name, fq
        self.private, self.line = private, line

    def __repr__(self):
        return f"{self.kind} {self.fq} (line {self.line})"


def parse(text, line_offset=0):
    """Parse one piece. Returns dict with decls, subnames, events,
    global-effect commands, final stack, stripped text."""
    stripped = strip_comments_strings(text)
    lines = stripped.split("\n")
    stack = []         # (kind, dotted-name-or-None, line)
    decls, subnames, events, globals_ = [], [], [], []
    errors = []
    current = None     # (kind, fq) of decl whose body we may scan
    for idx, line in enumerate(lines):
        lineno = line_offset + idx + 1
        m = NS_RE.match(line)
        if m:
            stack.append(("namespace", m.group(1), lineno))
            events.append(("namespace", m.group(1), lineno))
            current = None
            continue
        m = SECTION_RE.match(line)
        if m:
            stack.append(("section", m.group(1), lineno))
            events.append(("section", m.group(1), lineno))
            current = None
            continue
        if line.strip() == "mutual":
            stack.append(("mutual", None, lineno))
            events.append(("mutual", None, lineno))
            current = None
            continue
        m = END_RE.match(line)
        if m and line.startswith("end"):
            want = m.group(1)
            if not stack:
                errors.append(f"line {lineno}: end with empty stack")
            elif want is None:
                stack.pop()
            else:
                # pop up to and including the matching namespace
                names = [s[1] for s in stack]
                if want not in names:
                    errors.append(
                        f"line {lineno}: end {want} not on stack {names}")
                else:
                    while stack and stack[-1][1] != want:
                        stack.pop()
                    stack.pop()
            events.append(("end", want, lineno))
            current = None
            continue
        m = DECL_RE.match(line)
        if m and m.group("name"):
            ns = ".".join(s[1] for s in stack
                          if s[0] == "namespace" and s[1])
            name = m.group("name")
            if name.startswith("_root_."):
                fq = name[len("_root_."):]
            elif ns:
                fq = ns + "." + name
            else:
                fq = name
            d = Decl(m.group("kind"), name, fq,
                     "private" in m.group("mods"), lineno)
            decls.append(d)
            events.append(("decl", d, lineno))
            current = (d.kind, fq)
            continue
        g = GLOBAL_RE.match(line)
        if g:
            globals_.append((lineno, line.strip()[:80]))
        # structure fields / inductive constructors (subnames)
        if current and current[0] == "structure":
            fm = re.match(r"^\s{2,}([A-Za-z_][A-Za-z0-9_']*)\s*:", line)
            if fm and not line.startswith("  |"):
                subnames.append((current[1] + "." + fm.group(1),
                                 "field", lineno))
        if current and current[0] == "inductive":
            cm = re.match(r"^\s*\|\s*([A-Za-z_][A-Za-z0-9_']*)", line)
            if cm:
                subnames.append((current[1] + "." + cm.group(1),
                                 "ctor", lineno))
        if line and not line[0].isspace() and not DECL_RE.match(line):
            # a new top-level command ends field/ctor scanning,
            # unless it is a continuation keyword of the decl
            if not re.match(r"^(where|deriving|extends)\b", line):
                current = None
    return {
        "decls": decls, "subnames": subnames, "events": events,
        "globals": globals_, "stack": stack, "errors": errors,
        "stripped": stripped,
    }


def split_main(text):
    """Split main text into pre / normative / between / semantic /
    tail by the GENERATED markers (same markers as the sync tool)."""
    parts = {}
    pos = 0
    chunks = []
    for name, _path in TABLES:
        b = text.index(begin(name), pos)
        e = text.index(end(name), b)
        chunks.append((name, b, e))
        pos = e
    (n1, b1, e1), (n2, b2, e2) = chunks
    nl = text.index("\n", b1) + 1
    parts["pre"] = text[:b1]
    parts[n1] = text[nl:e1]
    parts["between"] = text[e1 + len(end(n1)):b2]
    nl2 = text.index("\n", b2) + 1
    parts[n2] = text[nl2:e2]
    parts["tail"] = text[e2 + len(end(n2)):]
    # 1-based line offset of each part within the main file
    parts["_offsets"] = {
        "pre": 0,
        n1: text[:nl].count("\n"),
        "between": text[:e1].count("\n"),
        n2: text[:nl2].count("\n"),
        "tail": text[:e2].count("\n"),
    }
    return parts


def unqualified_tokens(stripped):
    """Map identifier -> [line numbers] for tokens not preceded by
    a dot (i.e. not the tail of a qualified name / projection)."""
    hits = defaultdict(list)
    for idx, line in enumerate(stripped.split("\n")):
        for m in IDENT_RE.finditer(line):
            if m.start() > 0 and line[m.start() - 1] == ".":
                continue
            hits[m.group(0)].append(idx + 1)
    return hits


def skeleton(parsed_main):
    """Skeleton source: every main-file declaration as a Unit def,
    same namespace sequence.  Private is preserved."""
    out = ["-- skeleton generated by check_lean_split.py; "
           "name-coexistence probe only"]
    subs = defaultdict(list)
    for fq, _kind, _line in parsed_main["subnames"]:
        subs[fq.rsplit(".", 1)[0]].append(fq)
    stack = []  # (kind, name) mirroring the original file
    for kind, payload, _line in parsed_main["events"]:
        if kind == "namespace":
            stack.append((kind, payload))
            out.append(f"namespace {payload}")
        elif kind == "section":
            stack.append((kind, payload))
            out.append("section" + (f" {payload}" if payload else ""))
        elif kind == "mutual":
            stack.append((kind, None))  # skeleton defs need no mutual
        elif kind == "end":
            if payload is None:
                popped = [stack.pop()] if stack else []
            else:
                popped = []
                while stack:
                    popped.append(stack.pop())
                    if popped[-1][1] == payload:
                        break
            for pkind, pname in popped:
                if pkind == "mutual":
                    continue
                # Lean requires the scope name after `end` for a
                # named namespace; emit it explicitly.
                out.append("end" + (f" {pname}" if pname else ""))
        elif kind == "decl":
            d = payload
            priv = "private " if d.private else ""
            # emit by short (possibly dotted) name inside the
            # current namespace sequence
            out.append(f"{priv}def {d.name} : Unit := ()")
            for fq in subs.get(d.fq, []):
                short = fq[len(d.fq) + 1:]
                out.append(f"def {d.name}.{short} : Unit := ()")
    return "\n".join(out) + "\n"


def analyse():
    with open(MAIN, encoding="utf-8") as f:
        main_text = f.read()
    parts = split_main(main_text)
    offsets = parts.pop("_offsets")
    parsed = {k: parse(v, offsets[k]) for k, v in parts.items()}
    standalone = {}
    for name, path in TABLES:
        with open(path, encoding="utf-8") as f:
            standalone[name] = f.read()

    report = {}
    report["main_lines"] = len(main_text.splitlines())
    report["main_sha256"] = hashlib.sha256(
        main_text.encode("utf-8")).hexdigest()
    for name, path in TABLES:
        report[name + "_sha256"] = hashlib.sha256(
            standalone[name].encode("utf-8")).hexdigest()
        report[name + "_embedded_eq_standalone"] = (
            parts[name] == standalone[name]
            or parts[name] == standalone[name] + "\n"
            or parts[name] + "\n" == standalone[name])
        report[name + "_embedded_bytes_eq"] = (
            parts[name] == standalone[name])

    pieces = ["pre", "normative71", "semantic71"]
    fq = {p: [d.fq for d in parsed[p]["decls"]] for p in pieces}
    report["decl_counts"] = {p: len(fq[p]) for p in pieces}
    report["decl_kinds"] = {
        p: dict(Counter(d.kind for d in parsed[p]["decls"]))
        for p in pieces}
    report["private_counts"] = {
        p: sum(1 for d in parsed[p]["decls"] if d.private)
        for p in pieces}
    report["subname_counts"] = {
        p: len(parsed[p]["subnames"]) for p in pieces}
    report["parse_errors"] = {
        p: parsed[p]["errors"] for p in parsed}
    report["stack_at_part_end"] = {
        p: [s[1] for s in parsed[p]["stack"]] for p in parsed}
    report["between_tail_decls"] = {
        p: len(parsed[p]["decls"]) for p in ("between", "tail")}

    # exact FQ collisions, within and across pieces
    allfq = Counter(f for p in pieces for f in fq[p])
    report["duplicate_fq_in_main"] = sorted(
        f for f, c in allfq.items() if c > 1)
    report["collisions"] = {}
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            report["collisions"][f"{a} x {b}"] = sorted(
                set(fq[a]) & set(fq[b]))
    # subnames vs declarations of other pieces (and own piece)
    sub = {p: set(s[0] for s in parsed[p]["subnames"]) for p in pieces}
    report["subname_collisions"] = {}
    for a in pieces:
        for b in pieces:
            hit = sorted(sub[a] & set(fq[b]))
            if hit:
                report["subname_collisions"][f"{a} sub x {b} decl"] = hit
    # private FQ repeated across pieces (private mangling is
    # module-scoped; in one file a repeated private FQ is still a
    # duplicate-name error, so flag it separately too)
    priv = {p: set(d.fq for d in parsed[p]["decls"] if d.private)
            for p in pieces}
    report["private_collisions"] = {}
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            report["private_collisions"][f"{a} x {b}"] = sorted(
                priv[a] & priv[b])

    # global-effect commands per piece
    report["globals"] = {
        p: parsed[p]["globals"] for p in pieces}
    # deriving clauses generate typeclass instances for the piece's
    # own types (instance names live in the type's namespace, so a
    # cross-piece clash would need the same type FQ, already ruled
    # out above); @[...] attributes (e.g. @[simp]) would be a
    # forward interaction channel, so inventory both.
    report["deriving"] = {}
    report["attributes"] = {}
    for p in pieces:
        der = Counter()
        for line in parsed[p]["stripped"].split("\n"):
            m = re.search(r"\bderiving\s+(.+)$", line)
            if m:
                for cls in m.group(1).split(","):
                    der[cls.strip()] += 1
        report["deriving"][p] = dict(der)
        report["attributes"][p] = dict(Counter(
            re.findall(r"@\[[^\]]*\]", parsed[p]["stripped"])))

    # qualified cross-boundary references
    fqset = {p: set(fq[p]) for p in pieces}
    report["qualified_refs"] = {}
    for p in pieces:
        refs = Counter(QUAL_RE.findall(parsed[p]["stripped"]))
        own = {r: c for r, c in refs.items() if r in fqset[p]}
        other = {}
        for q in pieces:
            if q != p:
                hit = {r: c for r, c in refs.items() if r in fqset[q]}
                if hit:
                    other[q] = hit
        unknown = {r: c for r, c in refs.items()
                   if r not in fqset["pre"] | fqset["normative71"]
                   | fqset["semantic71"]}
        report["qualified_refs"][p] = {
            "to_own_decls": own, "to_other_pieces": other,
            "to_no_decl": unknown}
    # namespace-name mentions across the boundary
    report["namespace_mentions"] = {}
    for p in pieces:
        toks = unqualified_tokens(parsed[p]["stripped"])
        report["namespace_mentions"][p] = {
            ns: len(toks.get(ns, []))
            for ns in ("NormativeLaw71", "NormativeSemantic71",
                       "NormativeLaw", "Spec63", "V71")}

    # shadowing: unqualified tokens in a generated table matching a
    # TrueSharp-level body declaration (combined file would resolve
    # the token to TrueSharp.<name> before any root/core name), or
    # matching a NormativeLaw71 declaration for the semantic table.
    def level_names(piece, prefix):
        out = set()
        for f in fq[piece]:
            if f.startswith(prefix + "."):
                rest = f[len(prefix) + 1:]
                if "." not in rest:
                    out.add(rest)
        return out

    body_level = level_names("pre", "TrueSharp")
    norm_level = level_names("normative71", "TrueSharp.NormativeLaw71")
    sem_level = level_names("semantic71", "TrueSharp.NormativeSemantic71")
    report["level_name_counts"] = {
        "TrueSharp (body)": len(body_level),
        "TrueSharp.NormativeLaw71": len(norm_level),
        "TrueSharp.NormativeSemantic71": len(sem_level)}
    shadow = {}
    for piece, own in (("normative71", norm_level),
                       ("semantic71", sem_level)):
        toks = unqualified_tokens(parsed[piece]["stripped"])
        # declaration names themselves appear as tokens; exclude
        # tokens that are the piece's own level names
        hits = {}
        for tok in sorted(set(toks) & body_level - own):
            hits[tok] = toks[tok][:5]
        shadow[piece + " vs body TrueSharp-level"] = hits
    toks = unqualified_tokens(parsed["semantic71"]["stripped"])
    shadow["semantic71 vs NormativeLaw71-level"] = {
        tok: toks[tok][:5]
        for tok in sorted(set(toks) & norm_level - sem_level)}
    report["shadow_candidates"] = shadow
    return report, parsed, main_text


def main(argv):
    report, parsed, main_text = analyse()
    if "--skeleton-out" in argv:
        path = argv[argv.index("--skeleton-out") + 1]
        with open(path, "w", encoding="utf-8") as f:
            f.write(skeleton(parse(main_text)))
        print(f"wrote skeleton {path}")
    if "--json" in argv:
        print(json.dumps(report, ensure_ascii=False, indent=1,
                         default=str))
        return 0
    print(f"main {report['main_lines']} lines "
          f"sha256={report['main_sha256']}")
    for name, _ in TABLES:
        print(f"{name}: embedded==standalone "
              f"{report[name + '_embedded_bytes_eq']} "
              f"sha256={report[name + '_sha256']}")
    print("decl counts:", report["decl_counts"],
          "private:", report["private_counts"],
          "subnames:", report["subname_counts"])
    print("decl kinds:", report["decl_kinds"])
    print("parse errors:", report["parse_errors"])
    print("stack at part end:", report["stack_at_part_end"])
    print("between/tail decls:", report["between_tail_decls"])
    print("duplicate FQ in main:", report["duplicate_fq_in_main"])
    print("collisions:", report["collisions"])
    print("subname collisions:", report["subname_collisions"])
    print("private collisions:", report["private_collisions"])
    print("globals:", {k: v for k, v in report["globals"].items()})
    print("qualified refs:", json.dumps(
        report["qualified_refs"], ensure_ascii=False))
    print("namespace mentions:", report["namespace_mentions"])
    print("level name counts:", report["level_name_counts"])
    print("shadow candidates:", json.dumps(
        report["shadow_candidates"], ensure_ascii=False))
    ok = (not report["duplicate_fq_in_main"]
          and not any(report["collisions"].values())
          and not report["subname_collisions"]
          and not any(report["private_collisions"].values())
          and all(report[n + "_embedded_bytes_eq"] for n, _ in TABLES)
          and not any(report["parse_errors"].values())
          and all(not v for v in report["stack_at_part_end"].values())
          and not any(report["between_tail_decls"].values()))
    print("PASS" if ok else "FAIL",
          "split-boundary mechanical checks "
          "(shadow candidates need adjudication; see report)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
