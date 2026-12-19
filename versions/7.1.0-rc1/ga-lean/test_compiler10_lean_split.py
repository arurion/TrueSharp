#!/usr/bin/env python3
"""Compiler round 8B: split-compile cohabitation checks.

Pins check_lean_split.py results for the current Lean files
(reports/compiler10-lean.md): the three pieces compiled separately
in round 7 (body / normative71 / semantic71) have no exact
fully-qualified name collision, no structure-field / constructor
subname collision, no private-name collision, no unqualified-token
shadowing candidate against the body's TrueSharp-level names (or
NormativeLaw71 names for the semantic table), no qualified
cross-boundary reference, and no global-effect command other than
local `set_option ... in`.  Namespace stacks are empty at every
piece boundary and the embedded GENERATED regions are byte-equal
to the standalone tables.

Synthetic negative cases verify the detector itself fires on a
planted collision / shadowing token, so an all-zero result above
is not vacuous.  This is lexical analysis plus (in the report) a
skeleton cohabitation compile; it does not prove the combined
13,136-line file elaborates in one process, and no GA/freeze/
completion claim is made.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_lean_split as c  # noqa: E402


def main():
    report, parsed, _main = c.analyse()

    # compiler21 K08 fold-in: adjudicated overflow slices
    # (df9-38 bands + glyph/case words, 1685/922) folded
    # into the generator as adjband/adjword signals;
    # semantic table regenerated/re-synced and main header
    # paragraph added (main 13136 -> 13355 lines, clauses
    # 526, amb 66; candidate pair sets identical, pairs
    # only moved residual -> enumerated subset, header
    # residual 0/0, semantic71 decls 98 -> 113 for the
    # adjudicated mask + chunked pair-list proofs;
    # reports/compiler21-k08.md);
    # compiler22 K08: outside-candidate-generation
    # partition counted in the semantic header (same-line
    # share-nothing slice main 87 / amb 23 adjudicated at
    # the Python/test layer; header comment only, no
    # declaration or candidate pair changed, main
    # 13355 -> 13386 lines; reports/compiler22-k08.md);
    # compiler22 integration: spec edit (K05 cap 256)
    # regenerated tables, diff is spec-hash line only,
    # candidate pairs unchanged; pin follows identity.
    # compiler23 K08: gated-surface slice (both sides
    # backticked, shared df 2..5 surface token, main 67 /
    # amb 84) enumerated in Lean + adjudicated; semantic
    # decls 113 -> 122, private 30 -> 32, main header
    # paragraph added, main 13386 -> 13531 lines;
    # reports/compiler23-k08.md; tables then regenerated
    # for a parallel K05 spec edit (amb 66 -> 67, gated
    # slice amb 84 -> 85), main 13531 -> 13532 lines.
    # compiler24 K08: gated shared-backtick category
    # (main 841 / amb 0) enumerated in Lean (chunked
    # pair-list proof) + adjudicated; semantic decls
    # 122 -> 135, private 32 -> 34, main header paragraph
    # extended, main 13532 -> 13694 lines;
    # reports/compiler24-k08.md.  Pins follow measured
    # values; no expectation is loosened.
    assert report["main_lines"] == 13694, report["main_lines"]
    assert report["main_sha256"] == (
        "1f1fec0a2438fe301076515e723f221a85ecb9b8c6f86b73918c2361719bbe18")
    assert report["normative71_embedded_bytes_eq"]
    assert report["semantic71_embedded_bytes_eq"]
    assert report["decl_counts"] == {
        "pre": 899, "normative71": 46, "semantic71": 135}
    assert report["private_counts"] == {
        "pre": 83, "normative71": 25, "semantic71": 34}
    assert report["subname_counts"] == {
        "pre": 474, "normative71": 19, "semantic71": 47}
    assert not any(report["parse_errors"].values())
    assert all(not v for v in report["stack_at_part_end"].values())
    assert report["between_tail_decls"] == {"between": 0, "tail": 0}

    assert report["duplicate_fq_in_main"] == []
    assert all(not v for v in report["collisions"].values()), \
        report["collisions"]
    assert report["subname_collisions"] == {}
    assert all(not v for v in report["private_collisions"].values())

    # only local set_option ... in; no instance/notation/macro/
    # syntax/elab/open/export/variable/attribute/initialize
    for piece, cmds in report["globals"].items():
        for _line, text in cmds:
            assert text.startswith("set_option ") and \
                text.endswith(" in"), (piece, text)
    assert [len(report["globals"][p])
            for p in ("pre", "normative71", "semantic71")] == [1, 1, 43]
    assert report["attributes"] == {
        "pre": {}, "normative71": {}, "semantic71": {}}
    # deriving only DecidableEq / Repr / BEq on own-piece types
    for piece, der in report["deriving"].items():
        assert set(der) <= {"DecidableEq", "Repr", "BEq"}, (piece, der)

    # no qualified TrueSharp.* reference to any declaration at all
    # (hence none across the boundary), and the body never mentions
    # the generated namespaces
    for piece, refs in report["qualified_refs"].items():
        assert refs == {"to_own_decls": {}, "to_other_pieces": {},
                        "to_no_decl": {}}, (piece, refs)
    assert report["namespace_mentions"]["pre"]["NormativeLaw71"] == 0
    assert report["namespace_mentions"]["pre"]["NormativeSemantic71"] == 0
    assert report["namespace_mentions"]["semantic71"]["NormativeLaw71"] == 0

    assert report["level_name_counts"] == {
        "TrueSharp (body)": 686,
        "TrueSharp.NormativeLaw71": 46,
        "TrueSharp.NormativeSemantic71": 135}
    assert all(not v for v in report["shadow_candidates"].values()), \
        report["shadow_candidates"]

    # detector is not vacuous: known tokens are found, and planted
    # collision / shadowing cases are detected
    toks = c.unqualified_tokens(parsed["normative71"]["stripped"])
    assert len(toks["sections71"]) == 6
    assert len(toks["List"]) == 37
    fake_a = c.parse("namespace TrueSharp\ndef Ty : Nat := 0\n"
                     "structure S where\n  fld : Nat\nend TrueSharp\n")
    fake_b = c.parse("namespace TrueSharp\nnamespace NormativeLaw71\n"
                     "def Ty : Nat := 1\ndef useIt : Nat := Ty\n"
                     "end NormativeLaw71\nend TrueSharp\n")
    fq_a = {d.fq for d in fake_a["decls"]}
    fq_b = {d.fq for d in fake_b["decls"]}
    assert fq_a == {"TrueSharp.Ty", "TrueSharp.S"}
    assert ("TrueSharp.S.fld", "field", 4) in fake_a["subnames"]
    # same short name under a different namespace is not an FQ
    # collision, but the unqualified use is a shadowing candidate
    assert not (fq_a & fq_b)
    body_level = {f.split(".")[1] for f in fq_a if f.count(".") == 1}
    fake_toks = c.unqualified_tokens(fake_b["stripped"])
    assert set(fake_toks) & body_level == {"Ty"}
    fake_c = c.parse("namespace TrueSharp\ndef Ty : Nat := 2\n"
                     "end TrueSharp\n")
    assert fq_a & {d.fq for d in fake_c["decls"]} == {"TrueSharp.Ty"}
    # comments/strings do not create phantom declarations
    fake_d = c.parse("/- def Ghost : Nat := 0 -/\n"
                     "def real : String := \"def Phantom\"\n")
    assert [d.fq for d in fake_d["decls"]] == ["real"]

    # skeleton holds every declaration exactly once
    skel = c.skeleton(c.parse(_main))
    assert skel.count(" : Unit := ()") == 899 + 46 + 135 + 474 + 19 + 47

    print("PASS compiler10 lean split cohabitation checks "
          "(decls 899+46+135, collisions 0, shadow candidates 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
