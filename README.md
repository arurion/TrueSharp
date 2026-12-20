# TrueSharp (True#)

TrueSharp is an experimental high-level language specification targeting the
TrueType virtual machine. It combines geometric topology control for font
hinting with runtime bytecode generation.

## Status

**TrueSharp 7.1.0-beta1 is a practical beta. It is not GA, not frozen,
and not a completion declaration.** The language specification, CLI, and
diagnostics may change incompatibly during the beta.

- A reference compiler CLI is included under `versions/7.1.0-rc1/`
  (working name 7.1.0-rc1, renamed to 7.1.0-beta1 on 2026-12-20).
  Start with its `README.md` and `docs/release-notes.md`, which list
  the supported scope and known limitations.
- The historical archive ends at TrueSharp 7.0.0-rc63.
- TrueSharp 7.0.0-rc64, limited-frozen on 2026-12-18 as a safe-core
  specification (not GA), is imported under `versions/7.0.0-rc64/`.
- Residual FAIL items are explicitly marked in
  `versions/7.1.0-rc1/STATUS.md`; they are not hidden.
- No GA or completion claim is made here.

## Repository layout

- [`HISTORY.md`](HISTORY.md) — version-by-version index of the imported archive
- [`archive/specs/`](archive/specs/) — TypeHint and TrueSharp specification drafts
- [`archive/lean/`](archive/lean/) — historical Lean 4 files
- [`archive/reports/`](archive/reports/) — historical verification reports
- [`archive/IMPORT-MAP.tsv`](archive/IMPORT-MAP.tsv) — original filenames,
  repository paths, sizes, and SHA-256 hashes
- [`versions/7.0.0-rc64/`](versions/7.0.0-rc64/) — limited-frozen rc64
  safe-core specification and verification assets (see its `IMPORT.md`)
- [`versions/7.1.0-rc1/`](versions/7.1.0-rc1/) — 7.1.0-beta1 practical beta (see its `IMPORT.md`)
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

TrueSharp 7.1.0-rc1 and later (`versions/7.1.0-rc1/`) are licensed under the
Apache License, Version 2.0 (Apache-2.0), decided 2026-12-20. See
[`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

The historical archive (`archive/`) and the limited-frozen 7.0.0-rc64
(`versions/7.0.0-rc64/`) predate this decision; whether Apache-2.0 applies
to them retroactively is undecided and is not asserted here.

Fonts generated or modified with TrueSharp are not covered by this license:
all rights in such output fonts belong to their respective creators and
rights holders.

The repository was made public with 7.1.0-beta1 on 2026-12-20.
