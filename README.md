# TrueSharp (True#)

TrueSharp is an experimental high-level language specification targeting the
TrueType virtual machine. It combines geometric topology control for font
hinting with runtime bytecode generation.

## Status

This repository is being prepared as a **private working repository**.

- The language is not complete.
- A generally usable compiler is not included yet.
- The imported archive ends at TrueSharp 7.0.0-rc63.
- Later work, including the limited-frozen 7.0.0-rc64 safe-core specification
  and the unfrozen 7.1.0-rc1 draft, has not been imported into this repository
  yet.
- No GA or completion claim is made here.

Public release is intended only after a usable compiler and its basic usage
documentation are available.

## Repository layout

- [`HISTORY.md`](HISTORY.md) — version-by-version index of the imported archive
- [`archive/specs/`](archive/specs/) — TypeHint and TrueSharp specification drafts
- [`archive/lean/`](archive/lean/) — historical Lean 4 files
- [`archive/reports/`](archive/reports/) — historical verification reports
- [`archive/IMPORT-MAP.tsv`](archive/IMPORT-MAP.tsv) — original filenames,
  repository paths, sizes, and SHA-256 hashes
- [`STATUS.md`](STATUS.md) — import scope and current limitations

## Archive provenance

The archive was imported from `TrueSharp.tar.bz2` on 2026-12-18. Its SHA-256 is:

```text
ad928725dabad70694aab9c9ab2a0ec7a647c399d7df78176a0f2a3a65b70cdb
```

Imported files were copied byte-for-byte. Only their repository paths were
normalized so that versions sort correctly on GitHub. The original filename of
every imported file is recorded in `archive/IMPORT-MAP.tsv`.

## License

No license has been selected yet. Until one is added, do not assume permission
to copy, modify, or redistribute the contents.
