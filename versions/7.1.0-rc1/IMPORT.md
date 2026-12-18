# Import note: 7.1.0-rc1 (unfrozen draft, round10)

Updated in this repository on 2026-12-19 from the round10 snapshot
package `TrueSharp-7.1.0-rc1-draft.zip` (superseding the round9
snapshot imported earlier the same day):

```text
SHA-256 172cb4e598bd6aa3bf4f4370ab57716799369751d72b2438c21ab48f326b1a2e
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the round reports; they are
not treated as success. Round10 adds expanded independent verification
and a coefficient audit of the critical-point generators plus a
result-preserving projection-range pruning (K04; completeness is still
not formally proven and extraction is still heavy with no performance
guarantee), nested-expression result relations, disjunctive signatures
and all-path conditional global writes (K05; unannotated direct-API
unit mismatches still pass through), MayLeakAsm protective lowering in
code generation (K06; the accepted range is not widened — leaking asm
functions remain `TH115`/`TH073`), and adjudication of all ambiguous
weak-signal pairs with a rare-token channel making the backtick-sharing
union df-independent (K08; surface overflow pairs remain unadjudicated
and the surface df dependence is not eliminated, so absence of
contradiction is still unproven). The branch-switch critical-point
defect fixed in round9 also exists on the limited-frozen rc64 side
(`versions/7.0.0-rc64/`); it is recorded only and **not fixed there**,
because rc64 is frozen. The rc64 tree was not touched by this import.
Every imported file matches `MANIFEST.sha256`; no package entries were
excluded during import. ELF binaries, generated fonts, and
`__pycache__` were excluded from the package itself, as recorded in the
workspace package record.
