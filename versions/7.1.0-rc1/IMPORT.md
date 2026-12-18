# Import note: 7.1.0-rc1 (unfrozen draft, round8)

Updated in this repository on 2026-12-19 from the round8 snapshot
package `TrueSharp-7.1.0-rc1-draft.zip` (superseding the round7
snapshot imported earlier the same day):

```text
SHA-256 c2a4e893f925889705c91b430b340aa2248d870ade77a9cb3b3459a3cdacfc31
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the round reports; they are
not treated as success. In particular, the round8 discovery that the
boundary-value branch-switch critical point can be missing from the
critical set (with a realizable input where the boundary value jumps
with no critical point in between) is the top-priority residual FAIL
and is **not fixed** in this snapshot. Every imported file matches
`MANIFEST.sha256`; no package entries were excluded during import.
ELF binaries, generated fonts, and `__pycache__` were excluded from
the package itself, as recorded in the workspace package record.
