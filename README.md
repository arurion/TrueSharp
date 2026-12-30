# TrueSharp (True#)

TrueSharp is an experimental high-level language specification targeting the
TrueType virtual machine. It combines geometric topology control for font
hinting with runtime bytecode generation.

## Status

**TrueSharp 7.1.0 is the formal release, declared 2026-12-30.**
The declaration means: within the supported scope (single TrueType
`glyf` fonts, the CLI, Standalone with UPEM 2048 outlines) there are
no known FAILs, out-of-scope inputs stop with diagnostics instead of
silently producing broken output, and claims stay within the measured
evidence. Known limitations remain and are listed in
`versions/7.1.0-rc1/LIMITATIONS.md`. Post-release maintenance is
best-effort and bug-fix centered; no next version is promised.
Distribution is the GitHub Release for tag `v7.1.0` only (not PyPI).

- A reference compiler CLI is included under `versions/7.1.0-rc1/`
  (working name 7.1.0-rc1; 7.1.0-beta1 on 2026-12-20,
  7.1.0-beta2 on 2026-12-25, formal 7.1.0 on 2026-12-30).
  Start with its `README.md` and `docs/release-notes.md`, which list
  the supported scope and known limitations.
- The historical archive ends at TrueSharp 7.0.0-rc63.
- TrueSharp 7.0.0-rc64, limited-frozen on 2026-12-18 as a safe-core
  specification (not GA), is imported under `versions/7.0.0-rc64/`.
- Residual FAIL items are explicitly marked in
  `versions/7.1.0-rc1/STATUS.md`; they are not hidden.

## Repository layout

- [`HISTORY.md`](HISTORY.md) — version-by-version index of the imported archive
- [`archive/specs/`](archive/specs/) — TypeHint and TrueSharp specification drafts
- [`archive/lean/`](archive/lean/) — historical Lean 4 files
- [`archive/reports/`](archive/reports/) — historical verification reports
- [`archive/IMPORT-MAP.tsv`](archive/IMPORT-MAP.tsv) — original filenames,
  repository paths, sizes, and SHA-256 hashes
- [`versions/7.0.0-rc64/`](versions/7.0.0-rc64/) — limited-frozen rc64
  safe-core specification and verification assets (see its `IMPORT.md`)
- [`versions/7.1.0-rc1/`](versions/7.1.0-rc1/) — formal 7.1.0 (working-name directory; see its `IMPORT.md`)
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

As confirmed on 2026-12-25, Apache-2.0 does **not** apply retroactively
to the historical archive (`archive/`, TypeHint 1.0 through rc63) or the
limited-frozen 7.0.0-rc64 (`versions/7.0.0-rc64/`). The authoritative
licensing-scope statement is [`NOTICE`](NOTICE).

Fonts generated or modified with TrueSharp are not covered by this license:
all rights in such output fonts belong to their respective creators and
rights holders.

The repository was made public with 7.1.0-beta1 on 2026-12-20.
