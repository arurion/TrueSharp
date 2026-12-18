# Import note: 7.0.0-rc64 (limited freeze)

Imported into this repository on 2026-12-19 from the frozen package
`TrueSharp-7.0.0-rc64-revision-draft.zip`:

```text
SHA-256 95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574
```

This is the 2026-12-18 stability-first **limited freeze** of the safe-core
specification. It is **not a GA declaration**. The frozen contents were not
modified during import; see `STATUS.md` and
`docs/TrueSharp-rc64-限定凍結宣言-2026-12-18.md` for the guaranteed scope,
the nine non-guaranteed areas, and the twelve next-version deferrals.

Known errata in the frozen text (Graphics State initialization in
§5.7.7.3) remain as frozen; the correction is in 7.1.0-rc1 only.

## Excluded during import

The following package entries were not imported, so `MANIFEST.sha256`
lists eight files that are intentionally absent here. Every imported file
matches its manifest hash.

- ELF binaries: `kit/patched/ftcmap`, `kit/patched/ftcmap2121`,
  `kit/patched/ftrun`, `kit/patched/ftrun2121`, `kit/patched/ftruncnt`,
  `kit/patched/ftruncnt32.elf`
- Empty generated logs: `logs/lean-draft-4.15.0-compile.log`,
  `logs/lean-draft-4.22.0-compile.log`
