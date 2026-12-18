# Import note: 7.1.0-rc1 (unfrozen draft, round12)

Updated in this repository on 2026-12-19 from the round12 snapshot
package `TrueSharp-7.1.0-rc1-draft.zip` (superseding the round11
snapshot imported earlier the same day):

```text
SHA-256 5df0781c9bc9e9975aa2b2d87a5a9a92212abf2c4dab1139a4251c925244e6b8
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the round reports; they are
not treated as success. Round12 expands the round9 branch-switch
critical-point fix impact measurement by a further 6,004 resolved
Tangut/Sazanami glyphs (cumulative 20,019 glyphs, zero signature
changes; 11,379 glyphs remain censored-by-budget and unmeasured, other
typefaces remain unmeasured, and extraction is still heavy with no
performance guarantee), adds annotation-dependent differencing at the
`prep_call` raw-value boundary (K05; unannotated direct-API unit
mismatches still pass through), makes `build_plan` union an explicit
`may_leak_fns` set with the set derived from the given function
definitions and gives `scratch_demand`/`context_info` an omission
meaning (K06; the omission upper bound is not exact, and an explicit
set without `functions=` is still respected as the caller's claim), and
adds a same-section signal to the surface-overflow subset, adjudicating
137+56 new pairs (subset 616+202, zero confirmed contradictions; the
remaining 1,667+816 overflow pairs stay unadjudicated and the surface
df dependence is not eliminated, so absence of contradiction is still
unproven). The acceptance harness was re-run at integration: PASS 31 /
FAIL 0 **out of that harness's 31 cases only** (H01/H02 are
re-listings; other suites are not summed into that denominator), and
the harness cannot run to PASS from this tree alone because ELF
dependencies are excluded. The branch-switch critical-point defect
fixed in round9 also exists on the limited-frozen rc64 side
(`versions/7.0.0-rc64/`); it is recorded only and **not fixed there**,
because rc64 is frozen. The rc64 tree was not touched by this import.
Every imported file matches `MANIFEST.sha256`; no package entries were
excluded during import. ELF binaries, generated fonts, and
`__pycache__` were excluded from the package itself, as recorded in
the workspace package record.
