# Import note: 7.1.0-rc1 (unfrozen draft, round9)

Updated in this repository on 2026-12-19 from the round9 snapshot
package `TrueSharp-7.1.0-rc1-draft.zip` (superseding the round8
snapshot imported earlier the same day):

```text
SHA-256 e304cc1c1eacd33612bc040c313f30003545a5d63ca5025fb39b7926ec540455
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the round reports; they are
not treated as success. In particular, the round8 discovery that the
boundary-value branch-switch critical point could be missing from the
critical set is **fixed in this snapshot** (the branch-switch resultant
was corrected to the equidistant condition; this is a spec-conformance
fix that can change extraction results, with no signature change on the
415-glyph real-font sample). The same defect also exists on the
limited-frozen rc64 side (`versions/7.0.0-rc64/`); it is recorded only
and **not fixed there**, because rc64 is frozen. The rc64 tree was not
touched by this import. Every imported file matches
`MANIFEST.sha256`; no package entries were excluded during import.
ELF binaries, generated fonts, and `__pycache__` were excluded from
the package itself, as recorded in the workspace package record.
