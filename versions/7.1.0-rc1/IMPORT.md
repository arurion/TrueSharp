# Import note: 7.1.0-rc1 (unfrozen draft, round11)

Updated in this repository on 2026-12-19 from the round11 snapshot
package `TrueSharp-7.1.0-rc1-draft.zip` (superseding the round10
snapshot imported earlier the same day):

```text
SHA-256 69e99639b3e16c7c1f8f555e00aa0bd8b6bd7676623fd40441a2de763d57e4a9
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the round reports; they are
not treated as success. Round11 expands the round9 branch-switch
critical-point fix impact measurement to 14,015 glyphs with zero
signature changes (unmeasured glyphs and other typefaces remain
unmeasured; extraction is still heavy with no performance guarantee),
adds annotated-anchor propagation at the `prep_call` raw-value boundary
(K05; unannotated direct-API unit mismatches still pass through), adds
MayLeakAsm protection for hand-built `hcall` arguments and derived
`build_plan` accounting (K06; the accepted range is not widened —
leaking asm functions remain `TH115`/`TH073`), classifies all surface
overflow pairs and adjudicates the signal subset of 479+146 pairs
(K08; the remaining 1,804+872 overflow pairs stay unadjudicated and
the surface df dependence is not eliminated, so absence of
contradiction is still unproven), and ports the 31-case acceptance
harness into this tree. The acceptance result is PASS 31 / FAIL 0
**out of that harness's 31 cases only** (H01/H02 are re-listings; other
suites are not summed into that denominator), and the harness cannot
run to PASS from this tree alone because ELF dependencies are excluded.
The branch-switch critical-point defect fixed in round9 also exists on
the limited-frozen rc64 side (`versions/7.0.0-rc64/`); it is recorded
only and **not fixed there**, because rc64 is frozen. The rc64 tree was
not touched by this import. Every imported file matches
`MANIFEST.sha256`; no package entries were excluded during import. ELF
binaries, generated fonts, and `__pycache__` were excluded from the
package itself, as recorded in the workspace package record.
